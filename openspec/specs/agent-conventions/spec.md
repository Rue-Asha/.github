# agent-conventions Specification

## Purpose
TBD - created by archiving change ticket-system. Update Purpose after archive.
## Requirements
### Requirement: The agent acts as the GitHub App rue-asha-agent
The agent SHALL act through a GitHub App `rue-asha-agent` registered under `Rue-Asha` and installed on all repositories of `Rue-Asha` (so repos added later are covered), so that its branches, commits, PRs and issue comments are authored by `rue-asha-agent[bot]`; its private key SHALL never be stored in a repo.

Because the installation reaches every repo, including the out repos, the installation does not limit scope: the automation SHALL work only tickets whose repo is in `repos.in` of `contract.yml`, and SHALL NOT branch, commit, open PRs or comment in any other repo.

#### Scenario: App is installed on all repositories
- **WHEN** the App's installation for `Rue-Asha` is read (`GET /users/Rue-Asha/installation` with the App's JWT, then `GET /installation/repositories` with an installation token)
- **THEN** `repository_selection` is `all`, and the repository list contains every repo in `repos.in` that exists on GitHub (the private ones included)
- **proof:** manual (both calls need a token minted from the App's private key, which stays outside the repo; the spike unit runs them once and pastes the result as evidence)

#### Scenario: Ticket from a repo outside the system is not worked
- **WHEN** a ticket in a queue state comes from a repo that is not in `repos.in` (e.g. `rue-dotfiles`)
- **THEN** the automation does not claim it and writes nothing to that repo, although the App could
- **proof:** manual (contract for `ticket-automation`: no code in this change selects tickets; that change's orchestrator enforces `repos.in` and its tests carry this scenario)

### Requirement: The automation writes only claim and hand-back states
Status writes by the automation SHALL go through Rue's classic PAT with `project` scope (GitHub Apps cannot reach a user-owned Project, see design → To verify) and SHALL be limited to the claim and hand-back states `Planning`, `In development`, `Plan review`, `In review`, `Blocked`.

#### Scenario: Automation write set is pinned in the contract
- **WHEN** `bin/proof` reads `automation.writes` from `contract.yml`
- **THEN** it is exactly `Planning`, `In development`, `Plan review`, `In review`, `Blocked`, and contains no queue state and not `Done`
- **proof:** unit

### Requirement: One ticket, one branch, one PR
For ticket `#<nr>` with title slug `<slug>`, the automation SHALL work on branch `agent/<nr>-<slug>`, name the OpenSpec change `<nr>-<slug>` with the proposal linking the issue, open one PR in the issue's repo whose body starts with `Closes #<nr>`, keep plan and code in that same PR (draft while in `Plan review`), write PR titles and commits in English as usual in the repo, and archive the OpenSpec change inside the PR before merge; `contract.yml` SHALL hold these patterns under `conventions`.

#### Scenario: Branch, change and PR body derive from the issue
- **WHEN** `bin/proof` renders the `conventions` patterns of `contract.yml` for issue `12` with slug `quick-add`
- **THEN** the branch is `agent/12-quick-add`, the change is `12-quick-add`, and the PR body starts with `Closes #12`
- **proof:** unit

#### Scenario: Plan and code share one PR
- **WHEN** a feature ticket goes from `Plan review` through `Approved` to `In review`
- **THEN** the code commits land on the same branch and PR as the plan, and the PR leaves draft only at `In review`
- **proof:** manual (contract for `ticket-automation`: no code in this change opens PRs; that change's tests carry this scenario)

### Requirement: Blocked comment has a fixed shape
When the automation sets `Blocked`, it SHALL post one issue comment that starts with the line `### Blocked`, followed by a `Needs:` line (what Rue has to do or check) and a `Tried:` line (what the agent already did); `contract.yml` SHALL hold this shape under `conventions.blocked_comment`.

#### Scenario: Blocked comment shape is pinned in the contract
- **WHEN** `bin/proof` reads `conventions.blocked_comment` from `contract.yml`
- **THEN** it is the three line starts `### Blocked`, `Needs:`, `Tried:`, in that order
- **proof:** unit

