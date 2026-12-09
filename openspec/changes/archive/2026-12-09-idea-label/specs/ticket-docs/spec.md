## MODIFIED Requirements

### Requirement: contract.yml mirrors the specs for machines
`contract.yml` at the repo root SHALL be the machine-readable mirror of the specs that `bin/proof`, `bin/check-live` and the automation read; every value it holds SHALL appear in the specs, and a change to one SHALL change the other in the same commit.

#### Scenario: Every Status option in contract.yml appears in the lifecycle spec
- **WHEN** `bin/proof` compares `status.options` of `contract.yml` with the `ticket-lifecycle` spec (under `openspec/specs/`, or under the open change before archive)
- **THEN** every option appears in the spec as a backticked name, and the spec names no Status option that `contract.yml` lacks
- **proof:** unit

#### Scenario: The Ideas view and the idea label appear in the specs
- **WHEN** `bin/proof` reads the `ticket-board` and `ticket-anatomy` specs (under `openspec/specs/`, or under an open change before archive)
- **THEN** `ticket-board` names the view `Ideas`, `TABLE_LAYOUT` and the filter of that view from `contract.yml`, and `ticket-anatomy` names the label `forms.idea.label` from `contract.yml` as a backticked name
- **proof:** unit

### Requirement: README explains filing, the board and the runbooks
`README.md` SHALL explain how to file a ticket (the three forms, the label `idea` that only the Idea form sets, Ideas maturing in place, drafts converted before Ready), how the board works (Status table, the views `Board`, `My desk` and `Ideas` with the `Ideas` filter, `Track` and `Priority`), the Definition of Ready, the protection layers with the exact interaction-limit renewal command, and the Ship and post-merge runbooks with exact commands and no placeholders, including the by-hand steps that run `bin/create-labels` and create the `Ideas` view.

#### Scenario: README has every section
- **WHEN** `bin/proof` reads the `##` headings of `README.md`
- **THEN** it finds "Filing a ticket", "How the board works", "Definition of Ready", "Protection", "Ship runbook" and "Post-merge runbook"
- **AND** the runbook sections contain no `<…>` placeholder
- **proof:** unit

#### Scenario: Relative links in the docs resolve
- **WHEN** `bin/proof` follows every relative Markdown link in `README.md` and `AGENTS.md`
- **THEN** each target exists, where a link into `openspec/specs/` (the directory, or `<cap>/spec.md` in it) also passes while an open change under `openspec/changes/` still carries the matching `specs/` files that archive will move there
- **AND** an absolute link to `https://github.com/Rue-Asha/.github` is not followed (it exists only after Ship)
- **proof:** unit

#### Scenario: README names the idea label and the Ideas view
- **WHEN** `bin/proof` reads "Filing a ticket" and "How the board works" in `README.md`
- **THEN** "Filing a ticket" names the label from `forms.idea.label` as a backticked name, and "How the board works" names the view `Ideas` and its filter from `contract.yml`
- **proof:** unit

#### Scenario: Post-merge runbook has the label and Ideas view steps
- **WHEN** `bin/proof` reads "Post-merge runbook" in `README.md`
- **THEN** it holds a step that runs `bin/create-labels` (with its `--dry-run` preview) and a step that creates the `Ideas` view in the Project UI with layout table and the filter from `contract.yml`
- **AND** it says that `bin/check-live` stays red on "Scenario: Ideas view exists with its layout and filter" until that step is done
- **proof:** unit
