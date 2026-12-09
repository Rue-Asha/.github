# Scope: idea-label

Triage: tweak — label `idea` on the Idea form plus an Ideas table view in the contract, one session. Appetite: one evening.

## Problem
Ideas land in `Inbox` next to every other unready ticket, and nothing on the issue or the board marks them as Ideas, so Rue cannot list them. A user account has no Issue Types, so the mark has to be a label.

## Flows
- File an Idea: form `idea.yml` → issue gets label `idea` + joins the Project → shows in the `Ideas` view.

## In scope
- **S1** `idea.yml` sets `labels: [idea]`; `fix.yml` and `change.yml` set no label (`Track` covers them).
  - edges: label missing in a repo → the form still files the issue (GitHub ignores unknown labels), so S2 creates it everywhere.
- **S2** A script `bin/create-labels` creates label `idea` in every repo of `repos.in` from `contract.yml`, idempotent (`gh label create idea --force`). It is NOT run against GitHub in this change; Rue runs it by hand.
  - edges: a `--dry-run` flag prints the commands without calling `gh`, and the offline proof runs the script in that mode; repo list is read from `contract.yml`, not duplicated.
- **S3** `contract.yml` gains `label: idea` for the Idea form and a third view `{name: Ideas, layout: TABLE_LAYOUT, filter: "is:issue label:idea -status:Done"}`; `checks/` (offline contract/forms and `live_board.py`) know the view and the label, and `bin/proof` stays green.
  - edges: `bin/check-live` verifies the view against the live Project; it will be red on the Ideas view until Rue creates it (documented in the runbook), and that is expected, not a regression.
- **S4** README and the specs `ticket-board` and `ticket-anatomy` describe the `Ideas` view and the `idea` label, and the runbook gets two by-hand steps: run `bin/create-labels`, create the `Ideas` table view in the Project UI with the filter from the contract.
  - edges: none (docs).

## Non-goals
- Running `bin/create-labels` or creating the view against GitHub — Rue does it by hand, nothing leaves the machine here.
- Labels `fix` / `change` — `Track` already carries that.
- Removing the label when an Idea matures — decided below, the filter stays as-is.
- A Project-side field or Status for Ideas, Issue Types — not available/too large.

## Codebase touchpoints
- `.github/ISSUE_TEMPLATE/idea.yml` — add `labels`
- `bin/create-labels` — new
- `contract.yml` — view + label
- `checks/offline_forms.py`, `checks/offline_contract.py`, `checks/live_board.py`, `checks/offline_docs.py` — know view, label, script
- `README.md`, `openspec/specs/ticket-board/spec.md`, `openspec/specs/ticket-anatomy/spec.md`

## Risks
- R1 Live check red until the view exists → accepted: runbook names the step, same as other post-Ship checks.

## Decisions
- The filter stays `is:issue label:idea -status:Done`; Rue does NOT have to remove the label before `Ready` — smaller (no rule, no check), at the cost that matured Ideas stay listed until `Done`.
- No `fix`/`change` labels — `Track` covers it.

## Done when
- `idea.yml` has `labels: [idea]`, the other two forms have none.
- `bin/create-labels --dry-run` lists one `gh label create idea --force` per repo in `repos.in`.
- `contract.yml` lists the `Ideas` view; `bin/proof` is green.
- README and both specs mention the view and the label; the runbook has the two by-hand steps.
- Nothing was written to GitHub.

## Split off
- none
