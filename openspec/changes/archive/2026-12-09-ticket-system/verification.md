verified-at: 6016f1d

# Verification: ticket-system (Layers 1-2, verifier, round 2)

## Layer 1: proof-full (`bin/proof && bin/check-live`)

Green, exit 0, 30 `ok` scenario lines (23 from `bin/proof`, 7 from `bin/check-live`; `bin/proof` also runs `openspec validate`). Tail of `bin/check-live`:

```
ok - Scenario: Board is public
note - Design-System skipped: private
note - dap-sync skipped: private
note - .github skipped: not on GitHub yet
ok - Scenario: Public in-scope repos report the account-wide limit
```

Round 2 (tip 6016f1d): b845f8e (interaction-limit check skips only on 404, fails if nothing checked) and 6016f1d (form hints are `placeholder`s) are green; new scenario "Untouched fields submit nothing" is `ok`.

Post-merge run (`bin/check-live --post-merge`, expected red before Ship, recorded once, not a gap):
red on "Scenario: Out repos opt out of the default forms" (R1), "Scenario: Every other in-scope repo has the pointer" (R2),
"Rue-Asha/.github is public" (R0), "default forms are offered" (R0). All four are the runbook below.

## Layer 2: spec coverage

| Scenario | proof | Evidence |
|---|---|---|
| App is installed on all repositories | manual (spike) | design.md "To verify", App installation: installation 190959646, `repository_selection: all`, 2026-12-09 |
| Ticket from a repo outside the system is not worked | manual (contract) | contract for `ticket-automation`; Rue's checklist |
| Automation write set is pinned in the contract | unit | `checks/offline_contract.py` "Scenario: Automation write set is pinned in the contract" ✓ |
| Branch, change and PR body derive from the issue | unit | "Scenario: Branch, change and PR body derive from the issue" ✓ |
| Plan and code share one PR | manual (contract) | contract for `ticket-automation`; Rue's checklist |
| Blocked comment shape is pinned in the contract | unit | "Scenario: Blocked comment shape is pinned in the contract" ✓ |
| Every form renders the seven headings in order | unit | "Scenario: Every form renders the seven headings in order" ✓ |
| Idea form requires only Why | unit | "Scenario: Idea form requires only Why" ✓ |
| Fix form requires Why, Description, Repro and Acceptance | unit | "Scenario: Fix form requires Why, Description, Repro and Acceptance" ✓ |
| Change form requires Why, Description, Outcome, Scope and Acceptance | unit | "Scenario: Change form requires Why, Description, Outcome, Scope and Acceptance" ✓ |
| Forms follow the issue-form syntax | unit | "Scenario: Forms follow the issue-form syntax" ✓ |
| Untouched fields submit nothing | unit | `checks/offline_forms.py` "Scenario: Untouched fields submit nothing" ✓ |
| Default config disables blank issues | unit | "Scenario: Default config disables blank issues" ✓ |
| Forms point at the contract Project | unit | "Scenario: Forms point at the contract Project" ✓ |
| An issue Rue files lands in Inbox | manual (post-merge) | post-merge checklist R3 |
| Definition of Ready is documented where tickets are filed | unit | "Scenario: Definition of Ready is documented where tickets are filed" ✓ |
| A Project draft does not go Ready | manual (Rue's judgement) | Rue's checklist |
| Cross-repo work is split into sub-issues | manual (filing convention) | Rue's checklist |
| A foreign comment does not steer the agent | manual (contract) | contract for `ticket-automation`; Rue's checklist |
| Board exists under the contract number | e2e | `checks/live_board.py` "Scenario: Board exists under the contract number" ✓ |
| Status options match the lifecycle | e2e | "Scenario: Status options match the lifecycle" ✓ |
| Renaming a Status option fails proof | unit | "Scenario: Renaming a Status option fails proof" ✓ |
| Contract fields exist with their options | e2e | "Scenario: Contract fields exist with their options" ✓ |
| Forms and contract set no labels | unit | "Scenario: Forms and contract set no labels" ✓ |
| Both views exist with their layout and filter | e2e | "Scenario: Both views exist with their layout and filter" ✓ |
| The three workflows are enabled | e2e | "Scenario: The three workflows are enabled" ✓ |
| Workflow targets are Done and Inbox | manual (UI only) | confirmed by Rue 2026-12-09 |
| Board is public | e2e | "Scenario: Board is public" ✓ |
| Board has no collaborators | manual (no read API) | confirmed by Rue 2026-12-09 |
| Public in-scope repos report the account-wide limit | e2e | "Scenario: Public in-scope repos report the account-wide limit" ✓ |
| Repo lists are pinned in the contract | unit | "Scenario: Repo lists are pinned in the contract" ✓ |
| Out repos opt out of the default forms | manual (post-merge) | `bin/check-live --post-merge` check of the same name, red until R1 (expected); post-merge checklist R1/R4 |
| Specs validate strictly | unit | "Scenario: Specs validate strictly" ✓ |
| Every Status option in contract.yml appears in the lifecycle spec | unit | "Scenario: Every Status option in contract.yml appears in the lifecycle spec" ✓ |
| README has every section | unit | "Scenario: README has every section" ✓ |
| Relative links in the docs resolve | unit | "Scenario: Relative links in the docs resolve" ✓ |
| This repo's AGENTS.md has the pointer | unit | "Scenario: This repo's AGENTS.md has the pointer" ✓ |
| Every other in-scope repo has the pointer | manual (post-merge) | `bin/check-live --post-merge` check of the same name, red until R2 (expected); post-merge checklist R2/R4 |
| Status kinds are pinned in the contract | unit | "Scenario: Status kinds are pinned in the contract" ✓ |
| Ticket outside a queue state is left alone | manual (contract) | contract for `ticket-automation`; Rue's checklist |
| Claim before work | manual (contract) | contract for `ticket-automation`; Rue's checklist |
| Next claim state by Track is pinned in the contract | unit | "Scenario: Next claim state by Track is pinned in the contract" ✓ |
| Solved block returns to its queue state | manual (board move) | Rue's checklist |
| No release or deploy option | unit | "Scenario: No release or deploy option" ✓ |
| Trigger cannot contradict the board | manual (contract) | contract for `ticket-automation`; Rue's checklist |

Gaps: none. 45 scenarios: 30 unit/e2e, 15 manual. All 30 unit/e2e scenarios appear as `ok` in the Layer 1 output.

Other spike results (design.md "To verify", 2026-12-09): the App cannot read or write a user-owned Project (D7 stands);
the App bot can comment and open PRs under the interaction limit (D9 stands); `projects:` needs write access (docs, D9 layer 3 stands);
interaction limit set, expires 2027-06-09 (renew before).

## Manual checklist (Rue)

- [x] Workflow targets are Done and Inbox: confirmed by Rue 2026-12-09
- [x] Board has no collaborators: confirmed by Rue 2026-12-09
- [x] App is installed on all repositories: spike evidence in design.md (installation 190959646, `repository_selection: all`, 2026-12-09)
- [ ] A Project draft does not go Ready: on the board, check that a draft is not moved to Ready by you
- [ ] Cross-repo work is split into sub-issues: read the README convention, it matches how you want to file
- [ ] Contract scenarios for `ticket-automation` (read the specs, accept them as the contract; tests live in that change): Ticket from a repo outside the system is not worked; Plan and code share one PR; A foreign comment does not steer the agent; Ticket outside a queue state is left alone; Claim before work; Trigger cannot contradict the board
- [ ] Solved block returns to its queue state: a board move by you, nothing to run here

## Post-merge checklist (README "Ship runbook" and "Post-merge runbook")

- [ ] R0: `gh repo create Rue-Asha/.github --public --source /home/Rue/Repos/RA-Echosystem/.github --remote origin`, then `git -C /home/Rue/Repos/RA-Echosystem/.github push -u origin main` (Ship; shipper pushes, Rue merges)
- [ ] R1: before merging, write `.github/ISSUE_TEMPLATE/config.yml` (`blank_issues_enabled: true`) into work-dotfiles, rue-dotfiles, Rue-Asha via `gh api -X PUT repos/Rue-Asha/<repo>/contents/...` (commands in README)
- [ ] R2: `## Tickets` pointer per in-scope repo, one `/flow --chore` each on `flow/tickets-pointer`: Life-Manager, Creative-Archive, Notes-Archive, Rues-Arcade, Rues-Cooking-Hub, Homelab-Managment, dap-sync (CLAUDE.md), ci (create AGENTS.md), Rue-Asha.github.io (create AGENTS.md)
- [ ] R2 Design-System: pointer waits for `flow/ecosystem-ui-revamp` to be merged (it adds the `AGENTS.md`); R4 stays red on Design-System until then
- [ ] R3: file one Idea via `https://github.com/Rue-Asha/.github/issues/new?template=idea.yml` ("Ticket system smoke test"), confirm Status `Inbox`, close as not planned (covers "An issue Rue files lands in Inbox")
- [ ] R4: `/home/Rue/Repos/RA-Echosystem/.github/bin/check-live --post-merge`, all `ok` except Design-System while skipped (covers "Out repos opt out of the default forms", "Every other in-scope repo has the pointer")
- [ ] R5: carry over the Life-Manager IT todos still wanted by hand as Ideas in `Rue-Asha/Life-Manager`

## Diffstat (`git diff --stat main...flow/ticket-system`)

25 files changed, 1832 insertions(+), 6 deletions(-)

Files: `.github/ISSUE_TEMPLATE/{change,config,fix,idea}.yml`, `AGENTS.md`, `README.md`, `bin/check-live`, `bin/proof`,
`checks/{lib,live_board,offline_contract,offline_docs,offline_forms,postmerge_rollout}.py`, `contract.yml`,
`openspec/changes/ticket-system/{design.md,flow.yaml,proposal.md,tasks.md}`, `openspec/changes/ticket-system/specs/{agent-conventions,ticket-anatomy,ticket-board,ticket-docs,ticket-lifecycle}/spec.md`.

## Screenshots

none (no UI in this change).

## Review

Round 1 (fresh reviewer, full diff main...4ae82f1): 2 findings, both fixed.
- [weak] checks/live_board.py:139 — interaction-limit check skipped a repo on any `gh` error (401/403/network), so it could pass with nothing checked. Fixed in b845f8e: skip only on 404, fail otherwise and when zero public repos were checked (red with `GH_TOKEN=invalid`: "Bad credentials (HTTP 401)").
- [spec mismatch] .github/ISSUE_TEMPLATE/{change,fix,idea}.yml — Scope/Acceptance hints were prefilled via `value:`, which satisfies `required: true` untouched and defeats the `_No response_` empty-section rule. Fixed in 6016f1d: hints moved to `placeholder:`, new scenario "Untouched fields submit nothing" (ticket-anatomy, proof: unit) with its check, red against the old forms first.

Round 2 (fresh reviewer scoped to the fix commits 49775cb..6016f1d): no findings.
