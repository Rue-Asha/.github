## Why

Work on Rue's IT projects is scattered over GitHub repos, the blog and Life-Manager todos, and no repo
has issues or a board. A later automation (`ticket-automation`) is meant to pick up tickets and turn them
into PRs unattended, which needs one board and a ticket contract a machine can act on without asking.
This change builds that board and contract; it does not build the automation.

Adopted into flow on 2026-12-09: the change was planned before flow, `design.md` (D1–D11) is the scope,
explore and Gate 0 are skipped.

## What Changes

- One public user-owned GitHub Project `Tickets for RA-Echosystem` under `Rue-Asha` with the ten-option `Status` field
  (D1, D2), `Track` and `Priority` fields (D6), a full board view and a "My desk" view, and the built-in
  workflows that set `Done` and start new items in `Inbox`.
- Three default issue forms (Idea, Fix, Change) in this public `Rue-Asha/.github` repo, all producing the
  same seven `###` headings and adding the issue to the Project (D5), plus a default `config.yml` with
  `blank_issues_enabled: false` so every ticket goes through a form. They reach every repo without own
  templates; the three out-of-scope repos opt out with their own `config.yml` (D8).
- The contract as OpenSpec specs (canonical after archive) plus `contract.yml`, its machine-readable
  mirror that the checks and later the automation read (D11).
- The GitHub App `rue-asha-agent`, installed on all repositories, with the in-scope list enforced by the
  contract and the orchestrator rather than the installation (D7, D8), and the account-wide
  interaction limit "collaborators only" (D9). Both are set up by the spike unit, which verifies the two
  open platform assumptions that decide D7 and D9.
- A harness for this config/docs repo: `bin/proof` (offline checks) and `bin/check-live` (read-only
  GitHub read-back), declared in a new `AGENTS.md` with `ship: merge`, `release: none`.
- `README.md` with how to file tickets, how the board works, the protection layers, and the Ship and
  post-merge runbooks (remote creation, opt-out, `## Tickets` pointers in every in-scope repo).

## Non-Goals

- Building the automation: poller, runner, run workflow, agent invocation, the autonomous ticket skill
  (`ticket-automation`).
- Life-Manager `it-projects` removal or dormancy, and the project link on todos: a separate change in
  Life-Manager.
- The blog project page "Ticket system": separate, written outside this change.
- A scripted migration of the Life-Manager IT todos (D11): Rue carries over what is still wanted by
  hand, as Ideas in `Inbox`.
- Verifying that GitHub Mobile can start a `workflow_dispatch` run: it needs the run workflow, which
  `ticket-automation` builds; that change carries the check.
- Establishing CI for this repo: it has no GitHub remote at planning time. Follow-up, decided at Gate 1:
  an "Establish CI" chore in `Rue-Asha/.github` right after Ship (`ci.yml`, security-baseline, dependabot,
  ⚠ `main` ruleset), not a unit here.
- Contract labels, issue types, issue fields, a `Size` field, a `Released` status (D4, D6).

## Done criteria

- [ ] `bin/proof` exits 0 and prints `ok - <name>` for every check, including every `unit` scenario.
- [ ] `bin/check-live` exits 0: Project `Tickets for RA-Echosystem` is public with the ten Status options, `Track`,
      `Priority`, the views "Board" and "My desk", the three built-in workflows enabled, and the
      interaction limit `COLLABORATORS_ONLY` on every public in-scope repo.
- [ ] `.github/ISSUE_TEMPLATE/` holds `idea.yml`, `fix.yml`, `change.yml` with the seven headings, the
      required flags from D5 and `projects: ["Rue-Asha/<number in contract.yml>"]`, and `config.yml` with
      `blank_issues_enabled: false`.
- [ ] `design.md` → "To verify" records the result and date of each spike; any decision it changed is
      updated before Gate 2.
- [ ] `README.md` explains filing, the board, the Definition of Ready, protection and renewal, and holds
      the Ship and post-merge runbooks with exact commands.
- [ ] `openspec validate --all --strict` passes; after archive the five specs sit in `openspec/specs/`.
- [ ] Post-merge (checklist in `verification.md`, not a build task): `bin/check-live --post-merge` exits 0
      (pointers in every in-scope repo, out repos opted out, forms visible).

## Appetite

Two build sessions (5 units in 3 waves) plus about one hour of post-merge runbook; more means cutting scope.

## Capabilities

### New Capabilities

- `ticket-board`: the Project, its fields, views, built-in workflows, visibility, repo scope and protection layers (D1, D6, D8, D9).
- `ticket-lifecycle`: the ten Status options, who sets each, queue/claim/hand-back sets, Done, no deploy state, Status as the only control channel (D2, D3, D4).
- `ticket-anatomy`: the heading set, the three issue forms, Definition of Ready, one repo per ticket, trusted agent input (D5).
- `agent-conventions`: the App identity and its write limits, branch/change/PR naming, the Blocked comment, archive in the PR (D7, D10).
- `ticket-docs`: where the contract lives, `contract.yml`, README, the `## Tickets` pointers (D11).

### Modified Capabilities

none (`openspec/specs/` is empty).

## Impact

- This repo: new `AGENTS.md`, `README.md`, `contract.yml`, `bin/proof`, `bin/check-live`, `checks/`,
  `.github/ISSUE_TEMPLATE/{idea,fix,change,config}.yml`.
- GitHub, in build (⚠, each on Rue's go): the App, the interaction limit, a throwaway spike Project, a
  spike issue and closed draft PR in `Rue-Asha/ci`, the Project `Tickets for RA-Echosystem` with fields, views, workflows
  and public visibility.
- GitHub, at Ship and after merge (runbook, not build tasks): the public `Rue-Asha/.github` remote, the
  opt-out `config.yml` in `work-dotfiles`, `rue-dotfiles`, `Rue-Asha`, and a `## Tickets` section in the
  instruction file of every other in-scope repo, each shipped per that repo's own policy.
- Ship: `AGENTS.md` keeps `ship: merge` for the repo, but the `live` flag caps this change at `pr`: the
  shipper pushes and opens the PR, Rue merges.
- Decided at Gate 1 (2026-12-09): the App is registered, installed and keyed in this change; `contract.yml`,
  the instruction-file fallback for pointers, `Inbox` on add, the title `Tickets for RA-Echosystem`, the empty-section rule
  and `blank_issues_enabled: false` are in scope; `Rue-Asha/ci` is the spike 2.4 probe repo (one closed
  draft PR stays there); R0 publishes the whole repo, `.claude/` and the ticket-automation design included.
