# ticket-board Specification

## Purpose
TBD - created by archiving change ticket-system. Update Purpose after archive.
## Requirements
### Requirement: One Project is the board for every in-scope repo
The system SHALL use exactly one user-owned GitHub Project, titled `Tickets for RA-Echosystem` and owned by `Rue-Asha`, as the single board for tickets from every in-scope repo; its number SHALL be recorded in `contract.yml` under `project.number`.

#### Scenario: Board exists under the contract number
- **WHEN** the Projects of `Rue-Asha` are read through the GraphQL API
- **THEN** the Project with the number from `contract.yml` exists, is open, and is titled `Tickets for RA-Echosystem`
- **AND** no other open Project of `Rue-Asha` is titled `Tickets for RA-Echosystem`
- **proof:** e2e

### Requirement: Status is a single-select field on the Project
The Project's built-in `Status` single-select field SHALL be the one source of truth for where a ticket stands, and SHALL carry exactly the ten options of the lifecycle, in this order: `Inbox`, `Ready`, `Planning`, `Plan review`, `Approved`, `In development`, `In review`, `Changes requested`, `Blocked`, `Done`.

Option names are stable identifiers that the automation queries; renaming, removing or adding an option is a breaking change of the contract.

#### Scenario: Status options match the lifecycle
- **WHEN** the `Status` field of the Project is read through the GraphQL API
- **THEN** its options are exactly the ten names above, in that order, with no extra option
- **proof:** e2e

#### Scenario: Renaming a Status option fails proof
- **WHEN** any Status option name in `contract.yml` differs from the ten names above
- **THEN** `bin/proof` fails and names the option that differs
- **proof:** unit

### Requirement: Track and Priority are Project fields
The Project SHALL have a single-select field `Track` with exactly the options `feature`, `tweak`, `fix`, `chore`, and a single-select field `Priority` with exactly the options `High`, `Medium`, `Low`; the repo of a ticket SHALL come from the built-in `Repository` field.

#### Scenario: Contract fields exist with their options
- **WHEN** the fields of the Project are read through the GraphQL API
- **THEN** `Track` has exactly `feature`, `tweak`, `fix`, `chore`
- **AND** `Priority` has exactly `High`, `Medium`, `Low`
- **AND** the built-in `Repository` field is present
- **proof:** e2e

### Requirement: Board and desk views
The Project SHALL have a view `Board` (board layout, columns by `Status`, all ten options, sliced by `Repository`) and a view `My desk` (board layout, columns by `Status`, filtered to the options where it is Rue's turn: `Inbox`, `Plan review`, `In review`, `Blocked`, without Ideas, which have their own view: filter suffix `-label:idea`, `extra_filter` in `contract.yml`).

#### Scenario: Both views exist with their layout and filter
- **WHEN** the views of the Project are read through the GraphQL API
- **THEN** a view `Board` with layout `BOARD_LAYOUT` groups its columns by `Status` and has no filter
- **AND** a view `My desk` with layout `BOARD_LAYOUT` groups its columns by `Status` and its filter admits exactly `Inbox`, `Plan review`, `In review`, `Blocked`, followed by `-label:idea`
- **proof:** e2e

#### Scenario: Board is sliced by Repository
- **WHEN** Rue opens the view `Board`
- **THEN** the slice panel lists the repos and filters the board by the one picked
- **proof:** manual (the API neither reads nor writes a view's slice field)

### Requirement: Every view shows the repo and the ticket fields
Every view SHALL show exactly the fields `Title`, `Repository`, `Status`, `Track`, `Priority`, `Parent issue`, `Sub-issues progress`, `Linked pull requests`, `Assignees`, recorded in `contract.yml` under `visible_fields`, so that a card or row names its repo and, for a sub-issue, its parent.

#### Scenario: Board and desk show the contract fields
- **WHEN** the visible fields of `Board` and `My desk` are read through the GraphQL API
- **THEN** each shows exactly the fields in `visible_fields` from `contract.yml` (the API reads them back in field order, not display order, so the check compares sets)
- **proof:** e2e

### Requirement: Built-in workflows keep Status in step with GitHub
The Project SHALL have the built-in workflows "Item closed" and "Pull request merged" enabled with target `Done`, and "Item added to project" enabled with target `Inbox`.

#### Scenario: The three workflows are enabled
- **WHEN** the workflows of the Project are read through the GraphQL API
- **THEN** "Item closed", "Pull request merged" and "Item added to project" are each present with `enabled: true`
- **proof:** e2e

#### Scenario: Workflow targets are Done and Inbox
- **WHEN** Rue opens the Project's Workflows page
- **THEN** "Item closed" and "Pull request merged" set `Status` to `Done`, and "Item added to project" sets `Status` to `Inbox`
- **proof:** manual (the API exposes only a workflow's name and enabled flag, never its target option)

### Requirement: The board is public and read-only for everyone but Rue
The Project SHALL be public and SHALL have no collaborators besides its owner `Rue-Asha`; items from private repos stay hidden from viewers without access.

#### Scenario: Board is public
- **WHEN** the Project is read through the GraphQL API
- **THEN** `public` is `true`
- **proof:** e2e

#### Scenario: Board has no collaborators
- **WHEN** Rue opens the Project's Settings → Manage access
- **THEN** only `Rue-Asha` is listed
- **proof:** manual (no read API lists the collaborators of a user-owned Project; only the write mutation exists)

### Requirement: Interaction limit on every public repo
An account-wide interaction limit "collaborators only" SHALL be active for `Rue-Asha`, so that issues, comments and PRs from anyone else are blocked on every public repo; it expires after at most six months and SHALL be renewed with the command in `README.md`.

#### Scenario: Public in-scope repos report the account-wide limit
- **WHEN** `interactionAbility` is read for every public repo in `repos.in` of `contract.yml`
- **THEN** each reports `limit: COLLABORATORS_ONLY` with `origin: USER` and an `expiresAt` in the future
- **proof:** e2e

### Requirement: Repo scope of the system
The in-scope repos SHALL be exactly `Life-Manager`, `Creative-Archive`, `Notes-Archive`, `Rues-Arcade`, `Rues-Cooking-Hub`, `Design-System`, `dap-sync`, `Homelab-Managment`, `ci`, `Rue-Asha.github.io` and `.github`; the out repos SHALL be exactly `work-dotfiles`, `rue-dotfiles` and `Rue-Asha`, and each out repo SHALL carry its own `.github/ISSUE_TEMPLATE/config.yml` so that it gets none of the default forms.

#### Scenario: Repo lists are pinned in the contract
- **WHEN** `bin/proof` reads `repos.in` and `repos.out` from `contract.yml`
- **THEN** they equal the two lists above, and no repo is in both
- **proof:** unit

#### Scenario: Out repos opt out of the default forms
- **WHEN** the default branch of each out repo is read through the API
- **THEN** it contains `.github/ISSUE_TEMPLATE/config.yml`
- **proof:** manual (post-merge: the opt-out lands in other repos at Ship via the README runbook; `bin/check-live --post-merge` runs the check "Scenario: Out repos opt out of the default forms")

### Requirement: Only the idea label is part of the contract
The label `idea` SHALL be the one label with contract meaning: it marks an issue filed through the `Idea` form, `contract.yml` names it once, as `forms.idea.label`, and no other label appears in the forms or in `contract.yml`. `fix` and `change` get no label, because `Track` carries that.

#### Scenario: Contract names only the idea label
- **WHEN** `bin/proof` walks every key of `contract.yml`
- **THEN** the only key that names a label is `forms.idea.label`, and its value is `idea`
- **proof:** unit

### Requirement: Ideas view
The Project SHALL have a view `Ideas` with table layout and the filter `is:issue label:idea -status:Done`, recorded in `contract.yml` under `views`, so that Rue can list every open Idea. The label is not removed when an Idea matures, so a matured Idea stays in the view until it is `Done`.

#### Scenario: Ideas view is pinned in the contract
- **WHEN** `bin/proof` reads `views` from `contract.yml`
- **THEN** it holds, after `Board` and `My desk`, exactly one view named `Ideas` with layout `TABLE_LAYOUT` and filter `is:issue label:idea -status:Done`
- **proof:** unit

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

