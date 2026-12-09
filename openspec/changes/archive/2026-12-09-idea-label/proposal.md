## Why

Ideas land in `Inbox` next to every other unready ticket, and nothing on the issue or the board marks
them as Ideas, so Rue cannot list them. A user account has no Issue Types, so the mark has to be a
label: `idea`, set by the Idea form and listed by a new `Ideas` table view.

## What Changes

- `idea.yml` sets `labels: [idea]`; `fix.yml` and `change.yml` stay without a label (`Track` covers them).
  The requirement "No label is part of the contract" becomes "Only the idea label is part of the contract".
- `contract.yml` gains `label: idea` on the Idea form and a third view
  `{name: Ideas, layout: TABLE_LAYOUT, filter: "is:issue label:idea -status:Done"}`.
- New script `bin/create-labels` creates the label `idea` in every repo of `repos.in`, idempotent
  (`gh label create … --force`), with a `--dry-run` that prints the commands and calls no `gh`. It is not
  run against GitHub in this change.
- `checks/` know the label, the view and the script: offline checks in `bin/proof` (forms, contract,
  script dry run, docs) and a live check for the `Ideas` view in `bin/check-live`.
- `README.md` describes the label and the view, and the post-merge runbook gets two by-hand steps: run
  `bin/create-labels`, create the `Ideas` table view in the Project UI.

## Capabilities

### New Capabilities

none

### Modified Capabilities

- `ticket-board`: the no-label rule allows exactly the `idea` label; new requirements for the `Ideas` view
  and for `bin/create-labels`.
- `ticket-anatomy`: the three forms differ also in that only `Idea` sets the label `idea`; a filed Idea
  shows in the `Ideas` view.
- `ticket-docs`: README covers the label, the view and the two runbook steps; the new contract values
  appear in the specs.

## Impact

- Files: `.github/ISSUE_TEMPLATE/idea.yml`, `contract.yml`, `bin/create-labels` (new),
  `checks/offline_forms.py`, `checks/offline_contract.py`, `checks/offline_labels.py` (new),
  `checks/offline_docs.py`, `checks/live_board.py`, `README.md`.
- Live state: none written by this change. `bin/check-live` stays red on the `Ideas` view until Rue creates
  it by hand (runbook R7); that is expected, not a regression.

## Non-Goals

- Running `bin/create-labels` or creating the `Ideas` view against GitHub: Rue does both by hand, nothing
  leaves the machine here.
- Labels `fix` / `change`: `Track` already carries that.
- Removing the label when an Idea matures: the filter stays `is:issue label:idea -status:Done`, so a
  matured Idea stays listed until `Done`.
- A Project-side field or Status for Ideas, and Issue Types: not available or too large.
- A live check that the label exists in every repo.

## Done criteria

- [ ] `idea.yml` has `labels: [idea]`; `fix.yml` and `change.yml` have no `labels` key.
- [ ] `bin/create-labels --dry-run` prints one `gh label create idea --repo Rue-Asha/<repo> --force` line
      per repo in `repos.in` and calls no `gh`.
- [ ] `contract.yml` lists the `Ideas` view and `forms.idea.label: idea`; `bin/proof` exits 0.
- [ ] `README.md` and the `ticket-board` and `ticket-anatomy` specs name the `Ideas` view and the `idea`
      label; the post-merge runbook has the steps "run `bin/create-labels`" and "create the `Ideas` view".
- [ ] Nothing was written to GitHub (no `gh label create`, no `gh api` write, no push).

## Appetite

One evening.
