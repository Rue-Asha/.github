# ticket-anatomy Specification

## Purpose
TBD - created by archiving change ticket-system. Update Purpose after archive.
## Requirements
### Requirement: One heading set for every ticket
Every ticket body SHALL use the same seven English `###` headings, in this order: `Why`, `Description`, `Outcome`, `Scope`, `Acceptance`, `Steps to reproduce`, `Open questions`; content under them may be in any language, and a section counts as empty when it holds nothing or only `_No response_` (what GitHub writes for an empty optional form field).

| Heading | Content |
|---|---|
| `### Why` | Problem or motivation, short |
| `### Description` | The problem in detail: what happens, where, links, files, specs, related issues |
| `### Outcome` | What is different afterwards |
| `### Scope` | `In:` … / `Out:` … |
| `### Acceptance` | Checkable points as a checklist |
| `### Steps to reproduce` | Steps that make the problem visible, then expected vs. actual (fixes) |
| `### Open questions` | Must be empty to go Ready |

#### Scenario: Every form renders the seven headings in order
- **WHEN** `bin/proof` reads the `body` of each form in `.github/ISSUE_TEMPLATE/`
- **THEN** its `textarea` labels are exactly the seven headings above, in that order, and match `headings` in `contract.yml`
- **proof:** unit

### Requirement: Three issue forms that differ only in what is required
The repo SHALL provide exactly three default issue forms, `Idea`, `Fix` and `Change`, each with all seven headings as `textarea` fields and no other input field, differing only in which fields are required at creation and in that `Idea` sets the label `idea` (`labels: [idea]`, the value of `forms.idea.label` in `contract.yml`) while `Fix` and `Change` set no label.

| Form | File | For | Required at creation | Label |
|---|---|---|---|---|
| Idea | `idea.yml` | capture quickly | title, `Why` | `idea` |
| Fix | `fix.yml` | something is broken | `Why`, `Description`, `Steps to reproduce`, `Acceptance` | none |
| Change | `change.yml` | feature / tweak / chore | `Why`, `Description`, `Outcome`, `Scope`, `Acceptance` | none |

#### Scenario: Idea form requires only Why
- **WHEN** `bin/proof` reads `idea.yml`
- **THEN** `Why` has `validations.required: true` and every other field is optional
- **proof:** unit

#### Scenario: Fix form requires Why, Description, Steps to reproduce and Acceptance
- **WHEN** `bin/proof` reads `fix.yml`
- **THEN** exactly `Why`, `Description`, `Steps to reproduce`, `Acceptance` have `validations.required: true`
- **proof:** unit

#### Scenario: Change form requires Why, Description, Outcome, Scope and Acceptance
- **WHEN** `bin/proof` reads `change.yml`
- **THEN** exactly `Why`, `Description`, `Outcome`, `Scope`, `Acceptance` have `validations.required: true`
- **proof:** unit

#### Scenario: Forms follow the issue-form syntax
- **WHEN** `bin/proof` reads each form
- **THEN** it has a non-empty `name`, `description` and `body`, every field has a unique `id` and a non-empty `label`, and every field `type` is `markdown` or `textarea`
- **proof:** unit

#### Scenario: Untouched fields submit nothing
- **WHEN** a form is filed with an optional or required field left untouched
- **THEN** the field carries no prefilled `value` (hints such as `In:` / `Out:` and `- [ ]` are `placeholder`s, which are not submitted), so GitHub's required check applies and an untouched optional section renders `_No response_`
- **proof:** unit

#### Scenario: Idea form sets the idea label
- **WHEN** `bin/proof` reads the `labels` key of `idea.yml`
- **THEN** it is exactly `[idea]`, and equals `[forms.idea.label]` from `contract.yml`
- **proof:** unit

#### Scenario: Fix and Change forms set no label
- **WHEN** `bin/proof` reads `fix.yml` and `change.yml`
- **THEN** neither has a `labels` key
- **proof:** unit

#### Scenario: An Idea filed where the label is missing is still filed
- **WHEN** Rue files an `Idea` in an in-scope repo that does not have the label `idea` yet
- **THEN** GitHub files the issue without the label and adds it to the board, and running `bin/create-labels` (post-merge runbook R6) is what makes the label exist in every repo
- **proof:** manual (GitHub's handling of an unknown form label needs a live repo without the label; nothing in this change files an issue)

#### Scenario: A filed Idea shows in the Ideas view
- **WHEN** Rue files an `Idea` through the form after the label exists (R6) and the `Ideas` view exists (R7)
- **THEN** the issue carries the label `idea` and appears in the `Ideas` view with `Status` `Inbox`
- **proof:** manual (post-merge: needs the label and the view created by hand on GitHub and a filed issue; Rue checks it with the next Idea he files after R6 and R7)

### Requirement: Every form field explains itself
Every `textarea` in the three forms SHALL carry a one-sentence `description`, the same text for the same heading in every form:

| Heading | Description |
|---|---|
| `Why` | The problem or the reason for the ticket, in a sentence or two. |
| `Description` | What happens and where, with links, files and related issues. |
| `Outcome` | What is different once this is done. |
| `Scope` | What this ticket covers (In) and what it leaves out (Out). |
| `Acceptance` | Points that can be checked off once it works. |
| `Steps to reproduce` | Steps that make the problem visible, then expected vs. actual. |
| `Open questions` | Anything still undecided. Leave it empty once the ticket is ready. |

#### Scenario: Every field has the same description in every form
- **WHEN** `bin/proof` reads the textareas of `idea.yml`, `fix.yml` and `change.yml`
- **THEN** every textarea has a non-empty `description`, and the descriptions per heading are equal across the three forms
- **proof:** unit

### Requirement: Blank issues are switched off by default
The repo SHALL provide a default `.github/ISSUE_TEMPLATE/config.yml` with `blank_issues_enabled: false`, so that in every repo that inherits the defaults a new issue goes through one of the three forms and gets the heading set and the Project link.

#### Scenario: Default config disables blank issues
- **WHEN** `bin/proof` reads `.github/ISSUE_TEMPLATE/config.yml`
- **THEN** it parses as YAML and `blank_issues_enabled` is `false`
- **proof:** unit

### Requirement: Forms add the issue to the board
Every form SHALL carry `projects: ["Rue-Asha/<number>"]` with the Project number from `contract.yml`, so that an issue filed by someone with write access lands on the board; issues from anyone else SHALL NOT enter the board on their own.

#### Scenario: Forms point at the contract Project
- **WHEN** `bin/proof` reads the `projects` key of each form
- **THEN** it is the single entry `Rue-Asha/<project.number from contract.yml>`
- **proof:** unit

#### Scenario: An issue Rue files lands in Inbox
- **WHEN** Rue files an `Idea` through the form in `Rue-Asha/.github` after merge
- **THEN** the issue appears on the board with `Status` `Inbox`
- **proof:** manual (post-merge: the forms are live only once `.github` is public with the forms on `main`, and the check files a public issue; post-merge checklist item, the issue is closed as not planned afterwards)

### Requirement: Definition of Ready
Rue SHALL move a ticket to `Ready` only when it is an issue in a repo (not a Project draft), `Why`, `Description`, `Outcome`, `Scope` and `Acceptance` are filled (and `Steps to reproduce` for Track `fix`), `Open questions` is empty, and `Track` is set; `README.md` SHALL state these four points.

#### Scenario: Definition of Ready is documented where tickets are filed
- **WHEN** `bin/proof` reads the "Definition of Ready" section of `README.md`
- **THEN** it names the four points: issue not draft, the five sections (plus `Steps to reproduce` for fixes), empty `Open questions`, `Track` set
- **proof:** unit

#### Scenario: A Project draft does not go Ready
- **WHEN** a raw idea exists only as a Project draft in `Inbox`
- **THEN** Rue converts it to an issue in one repo before moving it to `Ready`
- **proof:** manual (Rue's judgement at the board; GitHub cannot block a Status change, and `ticket-automation` re-checks the Definition of Ready before it claims)

### Requirement: A ticket lives in one repo
An issue SHALL live in exactly the repo it was opened in, shown by the Project's `Repository` field; work spanning repos SHALL be a parent issue in the lead repo (the repo the work starts from) with one sub-issue per repo, and the parent SHALL NOT live in `.github` unless `.github` is the lead repo.

#### Scenario: Cross-repo work is split into sub-issues
- **WHEN** a ticket needs changes in two repos
- **THEN** it is a parent issue in the lead repo with one sub-issue in each repo, and each sub-issue gets its own PR
- **proof:** manual (a filing convention for Rue and the automation; GitHub's sub-issues need no configuration in this change)

#### Scenario: Design-System rollout has its parent in Design-System
- **WHEN** a Design-System change has to land in three apps
- **THEN** the parent issue lives in `Design-System` and the three sub-issues live in the app repos
- **proof:** manual (a filing convention for Rue)

### Requirement: Only Rue-Asha's text is instruction
The automation SHALL take as input the issue body plus comments authored by `Rue-Asha` only; comments by any other account SHALL be treated as data, never as instructions.

#### Scenario: A foreign comment does not steer the agent
- **WHEN** an issue has a comment by an account other than `Rue-Asha` that asks for a change
- **THEN** the automation does not act on it
- **proof:** manual (contract for `ticket-automation`: no code in this change reads comments; that change's brief filter and its tests carry this scenario)

