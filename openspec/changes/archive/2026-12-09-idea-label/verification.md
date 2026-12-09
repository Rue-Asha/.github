verified-at: eba9982

## Layer 1: `bin/proof` (green, rc=0)

```
ok - Scenario: Forms point at the contract Project
ok - Scenario: Idea form sets the idea label
ok - Scenario: Fix and Change forms set no label
ok - Scenario: Contract names only the idea label
ok - Scenario: Default config disables blank issues
ok - Scenario: Label script dry run lists one command per in-scope repo
ok - Scenario: Label script reads the repo list from the contract
ok - Scenario: Label script dry run calls no gh
```

`bin/check-live` was not run (reads live GitHub; expected red on "Ideas view exists with its layout and filter" until Rue creates the view by hand, R7).

## Layer 2: spec coverage

| Scenario | proof | Evidence |
|---|---|---|
| Idea form requires only Why | unit | `ok - Scenario: Idea form requires only Why` |
| Fix form requires Why, Description, Repro and Acceptance | unit | `ok` line in bin/proof |
| Change form requires Why, Description, Outcome, Scope and Acceptance | unit | `ok` line in bin/proof |
| Forms follow the issue-form syntax | unit | `ok` line in bin/proof |
| Untouched fields submit nothing | unit | `ok` line in bin/proof |
| Idea form sets the idea label | unit | `ok` line in bin/proof |
| Fix and Change forms set no label | unit | `ok` line in bin/proof |
| An Idea filed where the label is missing is still filed | manual (needs live repo without the label) | checklist |
| A filed Idea shows in the Ideas view | manual (post-merge, needs label and view) | checklist |
| Contract names only the idea label | unit | `ok` line in bin/proof |
| Ideas view is pinned in the contract | unit | `ok` line in bin/proof |
| Ideas view exists with its layout and filter | e2e (live) | `checks/live_board.py`, only in `bin/check-live`; not run, expected red until R7 |
| Label script dry run lists one command per in-scope repo | unit | `ok` line in bin/proof |
| Label script reads the repo list from the contract | unit | `ok` line in bin/proof |
| Label script dry run calls no gh | unit | `ok` line in bin/proof |
| Running the script creates the label everywhere | manual (writes labels to GitHub) | checklist |
| Every Status option in contract.yml appears in the lifecycle spec | unit | `ok` line in bin/proof |
| The Ideas view and the idea label appear in the specs | unit | `ok` line in bin/proof |
| README has every section | unit | `ok` line in bin/proof |
| Relative links in the docs resolve | unit | `ok` line in bin/proof |
| README names the idea label and the Ideas view | unit | `ok` line in bin/proof |
| Post-merge runbook has the label and Ideas view steps | unit | `ok` line in bin/proof |

Gaps: none.

## Manual checklist

- R6: run `bin/create-labels --dry-run`, then `bin/create-labels`; confirm label `idea` exists in each repo of `repos.in`.
- R7: create the `Ideas` view (table, filter `is:issue label:idea -status:Done`) in the Project UI; then `bin/check-live` goes green on the Ideas view check.
- File an Idea after R6/R7: it carries `idea` and shows in Ideas with Status `Inbox`.
- Optionally file an Idea in a repo without the label: it is still filed.

## Diffstat (main...flow/idea-label, excluding this file)

17 files changed, 476 insertions(+), 11 deletions(-)

## Review

Fresh-context review after round 1. Findings and resolution, checked against the diffs of b140a65, 26eaad4, 6faa878, eba9982:

- No weakened tests, no spec mismatch, no correctness findings. Removal of "Forms and contract set no labels" is justified by the delta spec rename; `checks/live_board.py` skipping views other than Board and My desk is justified by the unchanged "Board and desk views" requirement.
- [weak] `checks/offline_docs.py`: runbook check for "stays red until" was unscoped. Fixed in b140a65 and 26eaad4: the check now extracts the R7 step text, requires `bin/check-live` and the scenario name in it, and matches `red` and `until` (case-insensitive) only inside it. The mutation check is claimed in the fixer's report; it is not visible in the diff.
- [weak] `checks/offline_contract.py`: Ideas view position not pinned. Fixed in 6faa878: asserts views[:2] are Board, My desk (views[2] was already pinned). Mutation check as above, not visible in the diff.
- [gap] label script could hard-code owner or label. Fixed in eba9982: the scratch contract in `dry_run_reads_contract` now sets owner `Other-Owner` and label `spark` and expects them in the output. Mutation check as above, not visible in the diff.

## Screenshots

none
