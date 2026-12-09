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

### Requirement: No label is part of the contract
Labels SHALL NOT carry any contract meaning: no issue form sets a label, and nothing in `contract.yml` names a label.

#### Scenario: Forms and contract set no labels
- **WHEN** `bin/proof` reads every form in `.github/ISSUE_TEMPLATE/` and `contract.yml`
- **THEN** no form has a `labels` key and `contract.yml` has no label entry
- **proof:** unit

### Requirement: Board and desk views
The Project SHALL have a view `Board` (board layout, columns by `Status`, all ten options) and a view `My desk` (board layout, columns by `Status`, filtered to the options where it is Rue's turn: `Inbox`, `Plan review`, `In review`, `Blocked`).

#### Scenario: Both views exist with their layout and filter
- **WHEN** the views of the Project are read through the GraphQL API
- **THEN** a view `Board` with layout `BOARD_LAYOUT` groups its columns by `Status` and has no filter
- **AND** a view `My desk` with layout `BOARD_LAYOUT` groups its columns by `Status` and its filter admits exactly `Inbox`, `Plan review`, `In review`, `Blocked`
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

