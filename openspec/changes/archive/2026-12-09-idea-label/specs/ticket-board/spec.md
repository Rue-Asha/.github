## RENAMED Requirements

- FROM: `### Requirement: No label is part of the contract`
- TO: `### Requirement: Only the idea label is part of the contract`

## MODIFIED Requirements

### Requirement: Only the idea label is part of the contract
The label `idea` SHALL be the one label with contract meaning: it marks an issue filed through the `Idea` form, `contract.yml` names it once, as `forms.idea.label`, and no other label appears in the forms or in `contract.yml`. `fix` and `change` get no label, because `Track` carries that.

#### Scenario: Contract names only the idea label
- **WHEN** `bin/proof` walks every key of `contract.yml`
- **THEN** the only key that names a label is `forms.idea.label`, and its value is `idea`
- **proof:** unit

## ADDED Requirements

### Requirement: Ideas view
The Project SHALL have a view `Ideas` with table layout and the filter `is:issue label:idea -status:Done`, recorded in `contract.yml` under `views`, so that Rue can list every open Idea. The label is not removed when an Idea matures, so a matured Idea stays in the view until it is `Done`.

#### Scenario: Ideas view is pinned in the contract
- **WHEN** `bin/proof` reads `views` from `contract.yml`
- **THEN** it holds, after `Board` and `My desk`, exactly one view named `Ideas` with layout `TABLE_LAYOUT` and filter `is:issue label:idea -status:Done`
- **proof:** unit

#### Scenario: Ideas view exists with its layout and filter
- **WHEN** the views of the Project are read through the GraphQL API
- **THEN** a view `Ideas` with layout `TABLE_LAYOUT` exists and its filter equals the filter from `contract.yml`, compared with whitespace collapsed
- **AND** while the view is missing or differs, the check fails naming the view and the UI step that fixes it (post-merge runbook R7), which is the expected state until Rue creates the view
- **proof:** e2e

### Requirement: The idea label exists in every in-scope repo
The script `bin/create-labels` SHALL create the label named in `forms.idea.label` in every repo of `repos.in`, both read from `contract.yml` (the path in `CONTRACT` if set), under the contract `owner`, idempotently through `gh label create <label> --repo <owner>/<repo> --force`; with `--dry-run` it SHALL print those commands, one per line, and call no `gh`. Rue runs it by hand; no automation runs it.

#### Scenario: Label script dry run lists one command per in-scope repo
- **WHEN** `bin/proof` runs `bin/create-labels --dry-run` against the real `contract.yml`
- **THEN** it exits 0 and prints exactly one line `gh label create idea --repo Rue-Asha/<repo> --force` per repo of `repos.in`, in that order, and nothing else
- **proof:** unit

#### Scenario: Label script reads the repo list from the contract
- **WHEN** `bin/proof` runs `bin/create-labels --dry-run` with `CONTRACT` pointing at a scratch contract whose `repos.in` is `[alpha, beta]`
- **THEN** it prints exactly the two lines for `Rue-Asha/alpha` and `Rue-Asha/beta`
- **proof:** unit

#### Scenario: Label script dry run calls no gh
- **WHEN** `bin/proof` runs `bin/create-labels --dry-run` with a `gh` stub first on `PATH` that records every call
- **THEN** the script exits 0 and the stub records no call
- **proof:** unit

#### Scenario: Running the script creates the label everywhere
- **WHEN** Rue runs `bin/create-labels` without flags, once or again later
- **THEN** every `gh label create` call exits 0 and each repo of `repos.in` has the label `idea`
- **proof:** manual (writes labels to GitHub; Rue runs it by hand as post-merge runbook R6, nothing in this change leaves the machine)
