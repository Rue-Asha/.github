## MODIFIED Requirements

### Requirement: Three issue forms that differ only in what is required
The repo SHALL provide exactly three default issue forms, `Idea`, `Fix` and `Change`, each with all seven headings as `textarea` fields and no other input field, differing only in which fields are required at creation and in that `Idea` sets the label `idea` (`labels: [idea]`, the value of `forms.idea.label` in `contract.yml`) while `Fix` and `Change` set no label.

| Form | File | For | Required at creation | Label |
|---|---|---|---|---|
| Idea | `idea.yml` | capture quickly | title, `Why` | `idea` |
| Fix | `fix.yml` | something is broken | `Why`, `Description`, `Repro`, `Acceptance` | none |
| Change | `change.yml` | feature / tweak / chore | `Why`, `Description`, `Outcome`, `Scope`, `Acceptance` | none |

#### Scenario: Idea form requires only Why
- **WHEN** `bin/proof` reads `idea.yml`
- **THEN** `Why` has `validations.required: true` and every other field is optional
- **proof:** unit

#### Scenario: Fix form requires Why, Description, Repro and Acceptance
- **WHEN** `bin/proof` reads `fix.yml`
- **THEN** exactly `Why`, `Description`, `Repro`, `Acceptance` have `validations.required: true`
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
