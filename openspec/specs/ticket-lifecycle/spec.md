# ticket-lifecycle Specification

## Purpose
TBD - created by archiving change ticket-system. Update Purpose after archive.
## Requirements
### Requirement: Every Status option has one meaning and one owner
Each Status option SHALL have exactly the kind, owner and meaning below, and `contract.yml` SHALL list the kinds as `status.queue`, `status.claim`, `status.handback`, `status.initial` and `status.terminal`.

| Kind | Status | Set by | Meaning |
|---|---|---|---|
| queue | `Ready` | Rue | Ticket meets the Definition of Ready; next step by Track: `feature` → plan, else → build |
| queue | `Approved` | Rue | Plan accepted, build it |
| queue | `Changes requested` | Rue | Review comments on the open PR, work them in |
| claim | `Planning` | automation | Writing the OpenSpec plan as a draft PR, no code |
| claim | `In development` | automation, or Rue building by hand | Implementing, or working in review feedback |
| initial | `Inbox` | Rue, anyone, or the "Item added to project" workflow | Everything not yet ready, raw ideas included |
| handback | `Plan review` | automation | Draft PR with the plan is up |
| handback | `In review` | automation | PR with `Closes #<nr>` is up |
| handback | `Blocked` | automation | Needs something done or checked by hand; the Blocked comment says what |
| terminal | `Done` | GitHub | PR merged or issue closed; closed as not planned means won't do |

#### Scenario: Status kinds are pinned in the contract
- **WHEN** `bin/proof` reads `status` from `contract.yml`
- **THEN** `queue` is exactly `Ready`, `Approved`, `Changes requested`
- **AND** `claim` is exactly `Planning`, `In development`
- **AND** `handback` is exactly `Plan review`, `In review`, `Blocked`
- **AND** `initial` is `Inbox` and `terminal` is `Done`
- **AND** every one of the ten options belongs to exactly one kind
- **proof:** unit

### Requirement: Only queue states are picked up, and a claim comes first
The automation SHALL pick up only tickets in a queue state, SHALL set a claim state before it starts work so that two runs never take the same ticket, and SHALL continue on what the issue already links (draft PR, open PR with review comments) when it picks a ticket up again.

#### Scenario: Ticket outside a queue state is left alone
- **WHEN** the automation lists tickets and one is in `Inbox`, `Plan review`, `In review` or `Blocked`
- **THEN** it does not claim or touch that ticket
- **proof:** manual (contract for `ticket-automation`: no code in this change selects tickets; that change's tests carry this scenario)

#### Scenario: Claim before work
- **WHEN** the automation picks up a ticket in `Ready`, `Approved` or `Changes requested`
- **THEN** it sets `Planning` (Track `feature` from `Ready`) or `In development` (every other case) before any branch, commit or comment
- **proof:** manual (contract for `ticket-automation`: no code in this change claims tickets; that change's tests carry this scenario)

### Requirement: A parent issue is a container, never worked
An issue with sub-issues SHALL only group its sub-issues: Rue SHALL NOT move it to `Ready`, the automation SHALL NOT claim it in any state (`automation.claim_parents: false` in `contract.yml`), and it SHALL reach `Done` when Rue closes it.

#### Scenario: Parent rule is pinned in the contract
- **WHEN** `bin/proof` reads `automation.claim_parents` from `contract.yml`
- **THEN** it is `false`
- **proof:** unit

#### Scenario: A parent in a queue state is skipped
- **WHEN** the automation lists tickets and one in `Ready` has sub-issues
- **THEN** it does not claim or touch that ticket, and still works its sub-issues
- **proof:** manual (contract for `ticket-automation`: no code in this change selects tickets; that change's tests carry this scenario)

### Requirement: Features pass a plan gate, other tracks go straight to development
A ticket in `Ready` with Track `feature` SHALL move through `Planning` → `Plan review` → `Approved` before `In development`; a ticket in `Ready` with Track `fix`, `tweak` or `chore` SHALL move to `In development` directly; review feedback SHALL come back as `Changes requested`, never as `Approved`.

#### Scenario: Next claim state by Track is pinned in the contract
- **WHEN** `bin/proof` reads `status.next_claim` from `contract.yml`
- **THEN** `Ready` with `feature` maps to `Planning`, `Ready` with any other Track maps to `In development`, and `Approved` and `Changes requested` map to `In development`
- **proof:** unit

### Requirement: Blocked goes back to where it came from
A ticket SHALL enter `Blocked` only from `Planning` or `In development`, set by the automation together with a Blocked comment; once the need is solved, Rue SHALL move it back to the queue state it came from.

#### Scenario: Solved block returns to its queue state
- **WHEN** a ticket claimed from `Approved` is `Blocked` and Rue has done what the Blocked comment asks
- **THEN** Rue moves it back to `Approved`, not to `Ready`
- **proof:** manual (a board move by Rue; GitHub has no transition rules to enforce it, and nothing in this change moves cards)

### Requirement: The lifecycle ends at Done
The lifecycle SHALL end at `Done` (PR merged or issue closed); releases and infra deploys SHALL NOT be Status options, and an infra ticket is `Done` before it is applied.

#### Scenario: No release or deploy option
- **WHEN** `bin/proof` reads the Status options from `contract.yml`
- **THEN** none of them is named like a release or deploy step (`Released`, `Deployed`, `Applied`, `Shipped`)
- **proof:** unit

### Requirement: Status says what, a trigger only says when
Status SHALL be the only control channel: every agent step SHALL be derivable from the ticket and its Status alone, and a trigger (nightly schedule, "Run now", terminal call) SHALL carry at most which ticket to work, never what to do.

#### Scenario: Trigger cannot contradict the board
- **WHEN** a run is started for a ticket that is in `Inbox`
- **THEN** the automation does nothing with it, whatever the trigger says
- **proof:** manual (contract for `ticket-automation`: this change builds no trigger; that change's tests carry this scenario)

