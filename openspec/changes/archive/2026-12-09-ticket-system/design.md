## Context

Work on the IT projects is scattered: code and READMEs on GitHub, decisions on the blog,
ideas and todos in Life-Manager (`it_projects` + linked todos). There are ~13 repos under
the personal account `Rue-Asha` (no organization), most public, a few private
(Design-System, dap-sync, dotfiles). No repo has issues yet, no Project exists.

Goal is one central ticket system that a later automation can work through on its own:
pick up a ticket, implement it with a dedicated autonomous ticket skill, open a PR, and leave
only the PR review to Rue. `/flow` stays for Rue's interactive work; the automation and its
skill are the `ticket-automation` change.
This change builds the ticket system and its contract, not the automation.

### Platform constraints (personal account, researched 2026-12-08)

- **Projects v2 events:** `projects_v2_item` webhooks are org-only. A Status change on a
  user-owned project emits nothing a personal account can consume → automation must poll.
- **Auth:** `GITHUB_TOKEN`, fine-grained PATs and GitHub Apps cannot reach user-owned
  projects. Only a classic PAT with `project` + `repo` scope can. PRs opened with it are
  authored by Rue-Asha.
- **Auto-add:** one repo per auto-add workflow; Free allows 1, Pro 5. Not enough for 13 repos.
  Issue forms can add issues to a project via `projects:` when the filer has write access.
- **Default templates:** a public `Rue-Asha/.github` repo supplies default issue templates/forms
  to all repos (private too), all-or-nothing per repo: a repo with its own
  `.github/ISSUE_TEMPLATE` gets none of the defaults.
- **Labels:** per repo, no default-label setting for personal accounts, no native sync.
- **Issue types / issue fields:** documented as available for user-owned repos since Nov 2026,
  unverified (API probes returned 404).
- **Sub-issues:** 100 per parent, 8 levels, cross-repo. Issue dependencies exist, cross-repo unclear.
- **Project limits:** 50 fields, 50 options per single-select, 50k items.
- **Closing keywords:** `Closes Rue-Asha/<repo>#n` works cross-repo; the built-in
  "item closed" / "PR merged" workflows set Status=Done only for items already in the project.
- **CLI:** `gh project item-list --query "status:Ready" --format json --limit N` lists ready
  items with field values; `gh project item-edit` sets single-select fields by option id.

## Goals / Non-Goals

**Goals:**
- One GitHub Project as the single board across all repos.
- A ticket shape and lifecycle a machine can act on without asking.

**Non-Goals:**
- Building the automation (poller, runner, agent invocation).
- Integrating Life-Manager; its `it-projects` feature is not part of the system. Removing it or
  leaving it dormant is a separate change in Life-Manager (decided 2026-12-09).
- The blog project page "Ticket system": separate from this change (decided 2026-12-09).

## Decisions

### D1 — Status lives in a single-select field on the Project

The Project's `Status` field is the one source of truth for where a ticket stands. Rue moves
cards on the board; the automation reads the same field by polling and writes it when it
claims or hands back a ticket.

- **Why:** there is no event on user-project changes anyway, so labels lose their one
  advantage (triggering Actions). The classic PAT with `project` scope is required as soon
  as the automation writes anything to the project, so reading Status costs nothing extra.
  One place to move a card, no mirror to keep in sync.
- **Alternatives:**
  - *Labels (`status:ready` …):* agent needs only repo rights and Actions could fire on
    `labeled`, but board columns group by fields, not labels → a sync job and two truths.
  - *Issue field "Status":* would live on the issue itself, but personal-account support is
    unverified and it is unclear whether board columns can group by it. Revisit if a UI check
    shows it works.
- **Contract for the automation:** Status option names are stable identifiers (the poller
  queries `status:Ready`); renaming an option is a breaking change.
- **Assumed automation shape (not built here):** a scheduled poll, e.g. a nightly cron on the
  homelab, that works through Ready tickets by priority within a per-night budget. Nobody is
  there to answer questions at night, which shapes the lifecycle (D2).

### D2 — Lifecycle: ten Status options, planning and development kept apart

```
                      FEATURE
Inbox ─▶ Ready ─▶ Planning ─▶ Plan review ─▶ Approved ─▶ In development ─▶ In review ─▶ Done
                      FIX / TWEAK / CHORE                      ▲    ▲           │
Inbox ─▶ Ready ────────────────────────────────────────────────┘    │           │
                                                                    │           ▼
                                            Changes requested ◀─────┼─── (Rue reviews PR)
                                                                    │
Blocked ◀── agent, from Planning or In development ─────────────────┘ (Rue moves back when solved)
```

| Kind | Status | Set by | Meaning |
|---|---|---|---|
| Queue (agent may pick up) | `Ready` | Rue | Ticket is complete (Gate 0). Next step by track: feature → plan, else → build |
| | `Approved` | Rue | Plan accepted (Gate 1), build it |
| | `Changes requested` | Rue | Review comments on the open PR, work them in |
| Claimed (agent at work) | `Planning` | agent | Writing the OpenSpec plan as a draft PR, no code |
| | `In development` | agent (or Rue building by hand) | Implementing, or working in review feedback |
| Rue's turn | `Inbox` | Rue / anyone | Everything not yet ready, raw ideas included |
| | `Plan review` | agent | Draft PR with the plan is up |
| | `In review` | agent | PR with `Closes #n` is up |
| | `Blocked` | agent | Needs something done or checked by hand; the comment says what. Rue moves it back to the queue state it came from once solved |
| Terminal | `Done` | GitHub | PR merged / issue closed (built-in workflows). Closed as not planned = won't do |

- **Why:** a single Inbox, because the Priority field and the ticket's content already say
  how ripe an idea is; fewer columns, less upkeep. Planning and development are separate
  states so `In development` always means real implementation work. Features pass a plan
  gate (draft PR) before code, so Gate 1 survives an unattended night run; fix/tweak/chore
  go straight to development. Review feedback gets its own queue state instead of reusing
  `Approved`, so the board shows which tickets come back from review.
- **Alternatives:**
  - *Inbox + Shaping/Backlog column:* helps sorting while shaping tickets, but one more column
    to maintain for a solo board.
  - *One `In progress` for planning and building:* hides whether the agent is writing a plan or code.
  - *Features never autonomous:* Rue would start `/flow` by hand for every feature, which
    keeps the bulk of the work off the automation.
  - *Review feedback back to `Approved`:* works, but can't be told apart from first builds.
- **Contract:** only queue states (`Ready`, `Approved`, `Changes requested`) are picked up. Claim
  states are set by the automation before it starts, so two runs never take the same ticket.
  When it picks a ticket up again, the automation continues on what the issue already links
  (draft PR, open PR with review comments) instead of starting over.
- **Views:** a "my desk" view with only Rue's columns next to the full board, so ten options
  stay readable.

### D3 — Status says what, a trigger only says when

Every agent step is derivable from the ticket and its Status alone. A trigger carries at most
"which ticket" and never "what to do". The nightly cron, a manual "Run now" (`workflow_dispatch`,
from the web, GitHub Mobile or `gh workflow run`) and a terminal call all use the same entry point:
work ticket X (or every ticket in a queue state) according to its Status.

- **Why:** Status stays the only control channel (D1). A manual start is: move the card to a
  queue state, then press Run now. No trigger can contradict the board.
- **Alternatives:**
  - *Comment commands (`/build`, `/plan`) on the issue:* a second control channel that can
    disagree with Status ("Inbox, but the comment says build"). Allowed later only as a
    shortcut that sets Status and fires Run now.
  - *Cron only:* every manual start would wait for the night.
- **Out of scope (automation):** the workflow, the runner and where it runs. Noted for later:
  a self-hosted runner should not hang off a public repo (fork PRs could run code on it), and
  `.github` must stay public, so the run workflow belongs in a private repo. Scheduled
  workflows in public repos are disabled after 60 days without activity.

### D4 — Deployment is not part of the ticket lifecycle

A ticket ends at `Done` (PR merged). App releases (version tag → homelab auto-bump) and infra
deploys (Ansible/Terraform on the homelab) are separate, manually triggered jobs, not Status options.

- **Why:** releases bundle several merged tickets, and infra applies need Rue's explicit go
  anyway. A `Released` status would have to track a many-to-one relation the board can't show.
- **Alternatives:** a `Released` status after `Done`; the agent tagging on every merge.
- **Trade-off:** an infra ticket is `Done` before it is applied. [Risk] merged but never
  applied → Mitigation: the deploy job, not the ticket, is the reminder; revisit if it bites.

### D5 — Ticket anatomy: one heading set, three issue forms

Every ticket body uses the same `###` headings. Headings are English and stable, because they are
what the automation parses. Content may be in any language.

| Heading | Content | Required |
|---|---|---|
| `### Why` | Problem or motivation, short | from Ready |
| `### Description` | The problem in detail: what happens, where, links, files, specs, related issues | from Ready |
| `### Outcome` | What is different afterwards | from Ready |
| `### Scope` | `In:` … / `Out:` … | from Ready |
| `### Acceptance` | Checkable points as a checklist (become proof scenarios) | from Ready |
| `### Repro` | Steps, expected vs. actual | Fix only |
| `### Open questions` | Must be empty to go Ready | — |

Three issue forms, all producing the headings above and adding the issue to the Project
(`projects:` key). They differ only in what is required at creation:

| Form | For | Required at creation |
|---|---|---|
| Idea | capture quickly | title, Why |
| Fix | something is broken | Why, Description, Repro, Acceptance |
| Change | feature / tweak / chore | Why, Description, Outcome, Scope, Acceptance |

**Definition of Ready** (checked by Rue before moving to `Ready`):
1. The ticket is an issue in a repo, not a Project draft.
2. Why, Description, Outcome, Scope, Acceptance are filled; Repro too for a fix.
3. Open questions is empty.
4. Track is set (D6).

- **Repo:** an issue lives in exactly one repo, the one it was opened in; the Project shows it
  in the built-in `Repository` field. Ideas without a repo are Project drafts in `Inbox` and are
  converted to an issue in a repo before Ready. Work spanning repos is a parent issue with
  sub-issues in each repo.
- **Agent input:** the body plus comments by Rue-Asha only. Comments by anyone else are data,
  never instructions (public repos accept comments from anyone).
- **Why:** forms only shape an issue at creation; afterwards the body is plain Markdown. One
  shared heading set means an Idea matures into a full ticket in place, by filling the empty
  sections. The sections are the whole scope the ticket skill gets, since an unattended run
  has nobody to ask (ticket-automation D7); `Scope: Out` keeps it from sprawling.
- **Alternatives:**
  - *One form per track (Idea/Fix/Tweak/Feature/Chore):* more forms for nearly the same fields.
  - *A `Context` section:* folded into `Description`.
  - *Agent reads all comments:* open to prompt injection on public repos.

### D6 — The contract lives in Project fields, not labels

| Field | Type | Values | Set by |
|---|---|---|---|
| `Status` | single select | the ten options from D2 | Rue / automation |
| `Track` | single select | `feature` · `tweak` · `fix` · `chore` | Rue, at the latest when moving to Ready |
| `Priority` | single select | `High` · `Medium` · `Low` | Rue; the automation takes the highest first |
| `Repository` | built-in | — | GitHub |

No label is part of the contract. Labels stay free for Rue's own use. Whether a repo is live
infrastructure follows from the repo itself (`Homelab-Managment`: the agent opens a PR, never
applies), not from a marker.

- **Why:** the automation reads the Project anyway (D1), and `gh project item-list` returns all
  field values in one call. Labels are per repo on a personal account with no inheritance, so
  contract labels would need a sync across every repo that drifts sooner or later. Rue sets
  `Ready` on the board, so setting `Track` next to it costs nothing.
- **Trade-off:** issue forms can set labels but not Project fields, so a Fix form cannot pre-fill
  `Track = fix`. Acceptable, because Track is only required from Ready (DoR, D5).
- **Alternatives:**
  - *`track:*` labels:* the Fix form could set them automatically, but they need the cross-repo label sync.
  - *Issue types (Bug/Feature/Task):* don't map 1:1 onto the tracks, and unverified on the personal account.
  - *A `Size`/appetite field:* not needed; dropped.

### D7 — The agent acts as a GitHub App, Project writes go through Rue's token

The agent gets its own identity without a second GitHub account: a GitHub App registered under
Rue-Asha (e.g. `rue-asha-agent`) and installed on all of Rue-Asha's repositories (Rue, during the
build on 2026-12-09: "falls in Zukunft mehr dazu kommen"). Branches, commits,
PRs and issue comments come from `rue-asha-agent[bot]`. GitHub Apps cannot reach user-owned
Projects, so Status changes go through Rue's classic PAT (`project` scope).

- **Why:** Rue can formally approve or request changes on the agent's PRs (not possible on
  one's own PRs). "Instructions = comments by Rue-Asha" stays a clean rule, because the
  agent's own comments carry the bot's name. No second account, no second login.
  PRs opened with an App token trigger CI, unlike `GITHUB_TOKEN`.
- **Trade-off:** two credentials (App key + classic PAT), and Status changes in the Project
  history show Rue as the actor. The contract limits the automation to claim and hand-back
  states (`Planning`, `In development`, `Plan review`, `In review`, `Blocked`), so this is
  bookkeeping, not a trust gap.
- **Trade-off (install on all repositories, decided in build 2026-12-09):** the bot can write to
  repos outside the system too (the out repos `work-dotfiles`, `rue-dotfiles`, `Rue-Asha`), and a new
  repo is reachable without any install step. Scope is enforced by the contract (`repos.in` in
  `contract.yml`) and the orchestrator in `ticket-automation`, not by the installation.
- **Alternatives:**
  - *Machine account (separate GitHub user):* one identity for everything including the Project,
    but a second account to run. Fallback if the App route fails.
  - *Rue's PAT for everything + a comment marker:* nothing to set up, but no real approve, and
    every action looks like Rue.
- **To verify:** that a GitHub App really cannot read/write a user-owned Project (research
  confidence: medium). If it can, the classic PAT drops out.

### D8 — Scope: which repos are in the system

| In | Out |
|---|---|
| Life-Manager, Creative-Archive, Notes-Archive, Rues-Arcade, Rues-Cooking-Hub | `work-dotfiles` (work) |
| Design-System (private), dap-sync (private) | `rue-dotfiles` |
| Homelab-Managment (live: PR only, D6) | `Rue-Asha` (profile README) |
| ci, Rue-Asha.github.io (blog), `.github` | |

No repo has its own issue templates today, so the defaults from `.github` reach every repo,
including the ones that are out. An out repo gets its own `.github/ISSUE_TEMPLATE/config.yml`,
which switches the defaults off for that repo (all-or-nothing). The GitHub App (D7) is installed
on all repositories (decided in build 2026-12-09); which repos it may work in is set by this table
(`repos.in`), enforced by the orchestrator.

### D9 — Public board, read-only for everyone but Rue

The Project is public: a visible roadmap. Nobody but Rue can change anything that steers the
system. The protection has three layers:

1. **Board:** a public Project is read-only for everyone without collaborator access. No
   collaborators are added. Items from private repos stay hidden from viewers without access.
2. **Issues:** an account-wide interaction limit "collaborators only" (Settings → Moderation)
   blocks issues, comments and PRs from anyone else on every public repo. It expires after at
   most six months and has to be renewed.
3. **Contract, independent of 1 and 2:** only Rue sets `Ready` (D2), only Rue-Asha's comments are
   instructions (D5), and foreign issues don't enter the board on their own (the form's
   `projects:` needs write access). If the interaction limit lapses, outsiders can write but
   cannot steer anything.

- **Why:** layer 3 makes the system safe by design. Layer 2 keeps the public repos free of
  noise and prompt-injection attempts in the first place.
- **Trade-off:** with the interaction limit on, nobody can file a bug report from outside.
- **Alternatives:**
  - *Private board:* hides the roadmap, though issues on public repos stay public anyway.
  - *Locking each issue:* per issue, manual, can't cover issues others open.
- **To verify:** that the App's bot (D7) can still comment and open PRs while the limit is
  "collaborators only", and that `projects:` in a form really needs write access.
- **Renewal:** [Risk] the six-month limit lapses unnoticed → Mitigation: layer 3 holds anyway;
  renewing via `PUT /user/interaction-limits` is a candidate for the automation.

### D10 — One ticket, one branch, one PR

```
Ready ─▶ Planning ──────────────▶ Plan review ─▶ Approved ─▶ In development ─▶ In review
         branch agent/12-quick-add                same branch: code commits     draft → ready
         draft PR with only the OpenSpec          on top of the plan            for review
         artifacts (proposal, specs, tasks)
```

| What | Convention |
|---|---|
| Branch | `agent/<issue-nr>-<slug of the issue title>`, e.g. `agent/12-quick-add` |
| OpenSpec change | `<issue-nr>-<slug>`, same as the branch without prefix; the proposal links the issue |
| PR | lives in the issue's repo; body starts with `Closes #<nr>`. Cross-repo work = sub-issues with one PR each |
| PR title / commits | as usual in the repo, English |
| Blocked comment | fixed shape: `### Blocked`, then `Needs:` (what Rue has to do or check) and `Tried:` (what the agent already did) |
| Archive | the OpenSpec change is archived inside the PR before merge, same as Rue's manual `/flow` work |

- **Why:** the plan and its implementation sit in one PR history; Plan review and the final
  review happen in the same place. The `agent/` prefix separates the automation's branches from
  Rue's own `flow/` branches at a glance. The issue number in branch and change name makes the
  link to the ticket derivable without a lookup.
- **Alternatives:**
  - *Separate plan PR and code PR:* the plan lands on `main` even if the build fails, at the
    cost of two reviews and two merges per feature.
  - *`flow/<nr>-<slug>`:* same as manual flow branches, so agent work isn't recognisable.

### D11 — Documentation and migration

| What | Where |
|---|---|
| The contract (Status, fields, anatomy, conventions) | `openspec/specs/` in `.github`; canonical after archive, read by the automation |
| How to file tickets, how the board works | `README.md` in `.github` |
| Pointer for agents in each repo | a short `## Tickets` section in the `AGENTS.md` of every repo in D8, linking the contract |

**Migration:** none scripted. The Life-Manager IT todos are few and partly stale; Rue carries
over what is still wanted by hand, as Ideas in `Inbox`.

- **Why:** the specs are what an agent can check against; README stays setup, as the
  workspace documentation contract says. A script for a handful of stale todos would cost more
  than typing them, and it would publish public issues in bulk.

## Risks / Trade-offs

Collected from the decisions above; nothing new.

- [Risk] An infra ticket is merged but never applied (D4) → the deploy job is the reminder.
- [Risk] The six-month interaction limit lapses unnoticed (D9) → layer 3 holds anyway; the renewal
  command is in `README.md`, and `bin/check-live` goes red once it has expired.
- [Trade-off] Two credentials, App key and classic PAT (D7); the Project history shows Rue as actor.
- [Trade-off] With the interaction limit on, nobody outside can file a bug report (D9).
- [Trade-off] Forms cannot pre-fill `Track` (D6); it is required only from Ready.
- [Risk] Renaming a Status option breaks the automation (D1) → `bin/proof` pins the names.

## Harness and live steps

Adopted into flow on 2026-12-09; this design is the scope, explore and Gate 0 are skipped.

**Harness.** The repo has no `AGENTS.md`, no `proof` and no GitHub remote. Unit 1 creates them:

| Command | Does | Needs |
|---|---|---|
| `bin/proof` | offline checks: `openspec validate --all --strict`, `contract.yml` shape, forms, docs, links | python3 + PyYAML, `openspec` |
| `bin/check-live` | read-only GraphQL/REST read-back of the live GitHub state against `contract.yml` | `gh` logged in as Rue-Asha with `project` + `repo` scope |
| `bin/check-live --post-merge` | adds the checks that can only pass after Ship (pointers, opt-out, forms live) | same |

`proof` = `bin/proof`; `proof-full` = `bin/proof && bin/check-live` (declared by unit 3, when the
first live check exists); no `run`; `ship: merge`; `release: none`. Both print `ok - <name>` for every
passed check and `FAIL - <name>: <why>` otherwise, and exit non-zero on any failure. A failing live
check prints the exact command (or UI step) that would fix it, which makes `bin/check-live` the dry run
for every live step.

**Proof types in the specs.** `unit` = an offline check in `bin/proof` named `Scenario: <title>`.
`e2e` = a read-only live check in `bin/check-live` named `Scenario: <title>`. `manual (…)` = the reason
is given inline; `manual (post-merge: …)` scenarios have a scripted check in `bin/check-live
--post-merge` that the post-merge checklist runs.

**CI.** The config rule adds "Establish CI" only for a repo with a GitHub remote. This repo gets its
remote at Ship, so this change plans no CI group; CI and the `main` ruleset (⚠) are a follow-up chore (decided at Gate 1)
in this repo once the remote exists. Until then `proof` evidence is local only.

**Ship.** `AGENTS.md` declares `ship: merge` for the repo and keeps it, but the `live` flag caps this
change at `pr`: the shipper pushes and opens the PR, Rue merges. The remote `Rue-Asha/.github` (public, required by the default-templates mechanism) is created
at Ship, step R0 of the README's Ship runbook, not in a unit.

**Live steps: in build vs. runbook.**

| Step | When | How |
|---|---|---|
| Register the App, install it on all repositories | build, unit 2 | ⚠, UI, Rue's go |
| Throwaway spike Project (created, probed, deleted) | build, unit 2 | ⚠, `gh project`, Rue's go |
| Interaction limit "collaborators only" | build, unit 2 | ⚠, `gh api -X PUT /user/interaction-limits`, Rue's go |
| Spike issue + draft PR in `Rue-Asha/ci` | build, unit 2 | ⚠ irreversible (the closed PR stays visible), Rue's go |
| Create Project `Tickets for RA-Echosystem`, fields, views | build, unit 3 | ⚠, `gh project` / GraphQL, dry run = `bin/check-live` red list |
| Built-in workflow targets | build, unit 3 | ⚠, UI only (no API), read-back of `enabled` |
| Project visibility public | build, unit 3 | ⚠ irreversible (publishes the board), `gh project edit` |
| Create the public remote, push `main` | Ship, runbook R0 | ⚠ irreversible (publishes the repo) |
| Opt-out `config.yml` in the three out repos | Ship before merge, runbook R1 | ⚠, `gh api -X PUT …/contents/…` |
| `## Tickets` pointer in every other in-scope repo | post-merge, runbook R2 | one flow chore per repo, shipped per that repo's policy |
| File one Idea to see it land in `Inbox` | post-merge, runbook R3 | ⚠ public issue, closed as not planned |
| `bin/check-live --post-merge` | post-merge, runbook R4 | read-only |

In-build ⚠ steps stop the builder until Rue says go. Runbook steps are not tasks, so they cannot block
archive; they are the post-merge checklist in `verification.md`.

**Other repos.** flow-unit and flow-status cover one repo, so no unit edits another repo. The R2
pointers run after merge as one `/flow --chore` per repo: own branch `flow/tickets-pointer`, worktree
from `origin/main` after `git fetch`, shipped per that repo's `## Harness` → `ship:` (read on
`origin/main`, 2026-12-09):

| Repo | Instruction file on origin/main | ship | Local checkout |
|---|---|---|---|
| Life-Manager | `AGENTS.md` | merge (release: tag; a docs chore cuts no release) | yes |
| Creative-Archive | `AGENTS.md` | merge (release: tag, no release) | yes |
| Notes-Archive | `AGENTS.md` | ask | yes |
| Rues-Arcade | `AGENTS.md` | merge (release: tag, no release) | yes |
| Rues-Cooking-Hub | `AGENTS.md` | merge (release: tag, no release) | yes |
| Homelab-Managment | `AGENTS.md` | pr | yes |
| Design-System | none (local branch `flow/ecosystem-ui-revamp` adds `AGENTS.md`); R2 skips it until that branch is merged | none declared → ask | yes |
| dap-sync | `CLAUDE.md` (local untracked `AGENTS.md`) | push | yes (`~/Repos/Other-Projects/dap-sync`) |
| ci | none | none declared → ask | yes |
| Rue-Asha.github.io | none | none declared → ask | yes (`~/Repos/Other-Projects/Rue-Asha.github.io`) |
| work-dotfiles, rue-dotfiles, Rue-Asha (out) | n/a, R1 writes `config.yml` via the contents API | n/a (direct commit) | no |

## Contracts

Shared by units 1, 3, 4 and 5; unit 1 creates the files, later units only fill or extend them.

**`contract.yml`** (repo root), the machine-readable mirror of the specs:

```yaml
owner: Rue-Asha
project:
  title: Tickets for RA-Echosystem
  number: null            # unit 3 sets it after creating the Project
  public: true
status:
  options: [Inbox, Ready, Planning, Plan review, Approved, In development, In review, Changes requested, Blocked, Done]
  initial: Inbox
  queue: [Ready, Approved, Changes requested]
  claim: [Planning, In development]
  handback: [Plan review, In review, Blocked]
  terminal: Done
  next_claim:
    Ready: {feature: Planning, default: In development}
    Approved: In development
    Changes requested: In development
fields:
  Track: [feature, tweak, fix, chore]
  Priority: [High, Medium, Low]
views:
  - {name: Board, layout: BOARD_LAYOUT, group_by: Status, filter: null}
  - {name: My desk, layout: BOARD_LAYOUT, group_by: Status, show: [Inbox, Plan review, In review, Blocked]}
workflows:
  - {name: Item closed, target: Done}
  - {name: Pull request merged, target: Done}
  - {name: Item added to project, target: Inbox}
headings: [Why, Description, Outcome, Scope, Acceptance, Repro, Open questions]
ready:
  required: [Why, Description, Outcome, Scope, Acceptance]
  required_fix: [Repro]
  empty_marker: _No response_
forms:
  idea: {name: Idea, required: [Why]}
  fix: {name: Fix, required: [Why, Description, Repro, Acceptance]}
  change: {name: Change, required: [Why, Description, Outcome, Scope, Acceptance]}
repos:
  in: [Life-Manager, Creative-Archive, Notes-Archive, Rues-Arcade, Rues-Cooking-Hub, Design-System, dap-sync, Homelab-Managment, ci, Rue-Asha.github.io, .github]
  out: [work-dotfiles, rue-dotfiles, Rue-Asha]
app: rue-asha-agent
trusted_author: Rue-Asha
automation:
  writes: [Planning, In development, Plan review, In review, Blocked]
conventions:
  branch: 'agent/{nr}-{slug}'
  change: '{nr}-{slug}'
  pr_body_prefix: 'Closes #{nr}'
  blocked_comment: ['### Blocked', 'Needs:', 'Tried:']
```

**Check modules.** `bin/proof` runs every `checks/offline_*.py`; `bin/check-live` runs every
`checks/live_*.py`, and with `--post-merge` also every `checks/postmerge_*.py`. `checks/lib.py` holds
`scenario(name)` (registers a check, printed as `Scenario: <name>`), `check(name)` (non-scenario checks
such as `openspec validate`), `load_contract()`, `gh_graphql(query, **vars)` / `gh_rest(path)` (subprocess
to `gh`, read-only) and the runner. A check raises `AssertionError(<why>)`; a live check's message ends
with the fixing command. Each unit adds its own module, so units in one wave never edit the same file.

| Module | Unit |
|---|---|
| `checks/lib.py`, `checks/offline_contract.py` | 1 |
| `checks/live_board.py` | 3 |
| `checks/offline_forms.py` (forms and the default `config.yml`) | 4 |
| `checks/offline_docs.py`, `checks/postmerge_rollout.py` | 5 |

## Open Questions

None open. Resolved 2026-12-09: Life-Manager `it-projects` and the blog project page are both
separate from this change (see Non-Goals).

### To verify before or during the build

Unit 2 runs these as spikes in wave 1. The orchestrator records each result with its date here.

- A GitHub App cannot read/write a user-owned Project (D7; if it can, the classic PAT drops out).
  → Cannot: D7 and `agent-conventions` stand. Can read but not write: D7 stands, note it. Can write:
  the PAT drops out; D7, the `agent-conventions` requirement "The automation writes only claim and
  hand-back states" (credential sentence) and `ticket-automation` D5 are rewritten before unit 3.
  - **Result 2026-12-09: cannot (not even read).** Spike Project #1 (private) created as Rue. App installation
    token: `user.projectV2(number:1)` → 200, `NOT_FOUND` "Could not resolve to a ProjectV2 with the number 1.";
    `updateProjectV2` with the id from Rue's token → 200, `FORBIDDEN` "Resource not accessible by integration".
    Project deleted. D7 and `agent-conventions` stand; Status writes stay on Rue's classic PAT.
- The App's bot can comment and open PRs while the interaction limit is "collaborators only" (D9).
  → Can: D9 stands. Cannot: unit 2 stops and Rue picks between lifting the limit (layer 3 carries the
  safety, `ticket-board` loses the interaction-limit requirement) and the D7 fallback (a machine account
  added as collaborator, which changes D7).
  - **Result 2026-12-09: can.** Limit active (`COLLABORATORS_ONLY`, origin `USER`). App installation token on
    `Rue-Asha/ci`: comment on issue #6 → 201, `POST git/refs` `agent/0-spike-interaction-limit` → 201, `PUT
    contents/spike.txt` → 201, draft PR #7 → 201. Cleaned up: PR #7 closed (stays visible), branch deleted,
    issue #6 deleted. D9 stands.
- App installation (task 2.1, a live step).
  - **Result 2026-12-09:** installation 190959646 on Rue-Asha, `repository_selection: all` (Rue's choice, see
    D7), 13 repos incl. all 10 of `repos.in`; outside the system: Rue-Asha, rue-dotfiles, work-dotfiles.
    Permissions contents/issues/pull_requests write, metadata read, no others, no events.
- An issue form's `projects:` key adds the issue only when the filer has write access (D9).
  → Confirmed (docs, or a live test if Rue has a non-collaborator account): D9 layer 3 stands.
  Contradicted: foreign issues could land in `Inbox`; layer 3 still holds because only Rue sets `Ready`,
  and the README's Protection section says so. No structural change.
  - **Result 2026-12-09: confirmed (docs).** `syntax-for-issue-forms.md`, `projects` row: "The person
    opening the issue must have write permissions for the specified projects. If you don't expect people
    using this template to have write access, consider enabling your project's auto-add workflow."
    (https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/syntax-for-issue-forms).
    No live test (no non-collaborator account named). D9 layer 3 stands.
- Interaction limit, D9 layer 2 (task 2.3, not a question but a live step).
  - **Result 2026-12-09: set.** Before: `GET /user/interaction-limits` → `{}` (none). `PUT … limit=collaborators_only
    expiry=six_months` → 200, `expires_at 2027-06-09T14:00:24Z`. Read-back on `Rue-Asha/ci`: `COLLABORATORS_ONLY`,
    origin `USER`. Needs the `user` scope on Rue's token (`read:user` for the GET); renewal is due before 2027-06-09.
- GitHub Mobile can start a `workflow_dispatch` run (D3; automation concern, noted for later).
  → Not a spike here: it needs the run workflow, which `ticket-automation` builds; moved there.
