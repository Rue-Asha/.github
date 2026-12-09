## Context

The `ticket-system` change builds the board and its contract (Status lifecycle, ticket anatomy,
fields, App identity, branch/PR conventions) and leaves the automation out. This change is that
automation: something that picks up tickets in a queue state and works them into PRs, so only
the review is left to Rue.

Constraints that shape it:

- **Private person, no API billing.** Agent work runs on Rue's existing Claude Max subscription.
- **No events.** A user-owned Project emits nothing a personal account can consume; the
  automation polls (ticket-system D1).
- **Two credentials.** Project writes need Rue's classic PAT; Git, PRs and comments go through
  the GitHub App `rue-asha-agent` (ticket-system D7).
- **Provider independence.** Rue may drop Claude Code later; what is built here must survive that.

### Tooling research (2026-12-09)

| Option | Works on a subscription? | Verdict |
|---|---|---|
| `anthropics/claude-code-action` + `CLAUDE_CODE_OAUTH_TOKEN` (`claude setup-token`) | Yes, documented for Pro/Max | Usable as a step, not as the orchestrator (D1) |
| Unmodified `claude -p` with Rue's own login | Yes, draws from plan limits; a planned move to separate credit (announced 2026-05-13) is paused | **Chosen worker** (D2) |
| Claude Code cloud scheduled tasks (ex routines) | Yes, research preview, hourly caps | Ruled out: config lives at Anthropic, full lock-in |
| OpenHands | No: SDK supports only ChatGPT subscription login; Claude OAuth in third-party harnesses is blocked server-side since 2026-01 | Ruled out |
| Gemini CLI / `run-gemini-cli` | No: consumer login shut off 2026-06-18; action needs API key or Vertex | Ruled out, Gemini not wanted |
| Copilot coding agent | Separate subscription, assign-to-Copilot trigger | Ruled out: ignores the Status contract |

Policy wording (code.claude.com/docs/en/legal-and-compliance): subscription OAuth is "designed to
support ordinary use of Claude Code and other native Anthropic applications"; products built on
the Agent SDK should use API keys. Rue running the unmodified binary on Rue's own repos is inside
that. Anthropic changed these rules twice in 2026, hence D1.

Max limits that matter: a rolling 5-hour window plus a weekly cap across all models, shared with
Rue's interactive use. The window drains faster weekdays 05:00–11:00 PT, so night runs in Europe
are the cheap slot.

## Goals / Non-Goals

**Goals:**
- Queue-state tickets are worked unattended and handed back in a state the board shows.
- The provider-specific part is one replaceable step.

**Non-Goals:**
- Changing the ticket contract; this change consumes it.
- Merging, deploying or applying anything. Rue merges.
- A second worker (Gemini, Codex) now. The adapter makes it possible later.

## Decisions

### D1 — Own orchestrator, the agent CLI is one swappable step

The orchestrator (trigger, selection, claim, context, verification, hand-back) is Rue's own code.
The agent is called through one adapter, `run-worker <workdir> <brief>`, and nothing else in the
system knows which CLI sits behind it.

- **Why:** everything valuable (ticket contract, lifecycle, conventions, AGENTS.md, specs) is
  provider-neutral already. Building the flow inside a vendor product would tie it to that vendor;
  this way dropping Claude Code means rewriting one adapter.
- **Alternatives:**
  - *`claude-code-action` as orchestrator:* takes trigger handling off Rue's hands, but its
    triggers are comments/labels, not Project Status (polling is needed anyway), and the logic
    ends up in action inputs.
  - *Cloud scheduled tasks:* nothing to host, but config and runs live at Anthropic.
  - *OpenHands:* same layer as Claude Code (a harness), and can't use the subscription.

### D2 — First worker: unmodified `claude -p` on Rue's Max subscription

`run-worker` calls `claude -p` with the brief as prompt, `--output-format stream-json` as the
run log, a model, a turn limit, and an outer `timeout`. Auth is `CLAUDE_CODE_OAUTH_TOKEN` from
`claude setup-token`, tied to Rue's subscription, so it only lives on a machine Rue trusts.

- **Why:** the one harness the subscription covers, and the one Rue's skills, hooks and
  `~/.agents` setup are built for.
- **Risk:** the `-p` path is the one Anthropic already announced moving to separate credit.
  Fallback without touching the orchestrator: the monthly API credit included with Max, via an
  API key in the same adapter.

### D3 — Trigger: Actions workflow in a private repo, self-hosted runner on the homelab

A workflow in a private repo (e.g. `Rue-Asha/agent-runner`) with `schedule` (nightly),
`workflow_dispatch` (optional input `ticket`, e.g. `Life-Manager#12`) and a `concurrency` group so
runs never overlap. It runs on a self-hosted runner on the homelab and only calls
`orchestrate [ticket]`.

- **Why:** cron and "Run now" from GitHub Mobile/`gh workflow run` through one entry point
  (ticket-system D3). Private repo because a self-hosted runner must not hang off a public one,
  and scheduled workflows in private repos don't expire after 60 days. Homelab because Rue's skills
  and setup live there and long runs cost no Actions minutes.
- **Alternatives:** *systemd timer on the homelab:* no "Run now" from the phone.
  *GitHub-hosted runner:* skills and setup reinstalled every run, minutes billed.

### D4 — Orchestrator loop

```
select     gh project item-list → queue states → order → at most N per run
claim      Status → Planning | In development                    (classic PAT)
context    issue body + comments by Rue-Asha + linked PR + Rue's review comments → brief
workspace  fresh clone with the App token, check out agent/<nr>-<slug> if it exists
run        run-worker <dir> <brief>   (timeout, exit code)
verify     look at GitHub: what exists now?
hand back  Status per outcome (D6)
```

| Picked up in | Claim | Worker job | Expected outcome | Hand back |
|---|---|---|---|---|
| `Ready`, Track `feature` | `Planning` | OpenSpec plan, no code | draft PR with the plan | `Plan review` |
| `Ready`, `fix`/`tweak`/`chore` | `In development` | implement, proof, review | PR with `Closes #n` | `In review` |
| `Approved` | `In development` | build the plan on the same branch/PR | PR marked ready | `In review` |
| `Changes requested` | `In development` | work in Rue's review comments | new commits + replies | `In review` |

Order: `Changes requested`, then `Approved`, then `Ready`, each by Priority. Finishing started
tickets beats starting new ones.

### D5 — The orchestrator holds the PAT, the worker never sees it

The worker's environment gets the App installation token (`GH_TOKEN`, git identity
`rue-asha-agent[bot]`) and the OAuth token, nothing else. Only the orchestrator writes Status.

- **Why:** keeps ticket-system D7's limit (automation only sets claim/hand-back states) enforced
  by credentials rather than by prompt. The brief is also where the D5 trust rule is applied:
  only Rue-Asha's text enters as instruction, filtered before the agent sees it.

### D6 — Outcome is verified on GitHub, not parsed from the CLI

After the worker exits, the orchestrator checks the ticket's branch, PR and comments:

| Found | Status |
|---|---|
| draft PR with plan (planning job) | `Plan review` |
| ready PR with `Closes #n` / new commits after review | `In review` |
| `### Blocked` comment by the bot, newer than the claim | `Blocked` |
| none of these (crash, timeout, limit) | back to the queue state it came from + "run failed" comment |

- **Why:** GitHub is the interface between orchestrator and worker, so a new CLI needs no new
  output parser. A ticket can never stay stuck in a claim state.
- **On hitting the subscription limit:** stop the whole run, not just the ticket.

### D7 — A dedicated autonomous ticket skill, not `/flow` (provisional)

The worker runs a new skill built for unattended work. `/flow` is built for interactive work
(explore dialogue, three gates that wait for Rue, ship after Gate 2) and does not fit.

Current lean: the skill does most of the work and derives the steps itself; the orchestrator
only passes the relevant data (ticket, Status, mode, linked PR, review comments). To be settled
when the skill is built.

What the skill has to guarantee:
- Never asks; the ticket is the full scope. `Scope: Out` is a hard limit: if the work can't be done
  without crossing it, hand back as Blocked instead of growing.
- One run = one lifecycle step, ending in exactly one outcome from D6.
- Never merges, never applies (`Homelab-Managment`: PR only).
- Learnings go into the PR description at most, never into Rue's global instructions.
- Reusable from `/flow`: OpenSpec for the plan, the repo's proof, a fresh-context reviewer
  subagent, the ticket-system D10 conventions.

## Open Questions

- **Sandbox:** unattended means near-full permissions (`--dangerously-skip-permissions` or a wide
  allowlist). A throwaway container/VM per run instead of the runner host? How do skills, hooks
  and `~/.agents` get in?
- **Budget:** N tickets per night and a max runtime per ticket; how much of the weekly cap goes
  to the night?
- **Morning report:** job summary, a comment per ticket, a push notification?
- **Skill vs. brief:** how much the skill derives itself vs. what the orchestrator hands over (D7).
- **Orchestrator language:** bash + `gh` + `jq`, or TypeScript.

### To verify

- How `claude -p` signals a hit subscription limit (exit code, message) (D6).
- `claude -p` with `CLAUDE_CODE_OAUTH_TOKEN` works headless on the runner without an interactive
  login.
- A self-hosted runner in a private repo can pass the App token for repos the App is installed on.
