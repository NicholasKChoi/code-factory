# ENG-156 implementer report 5

Status: needs_review
Branch: eng-156-drive-cost-agent-lines, tip ab5513cefa324aa134a0759dbd10acbc1d659171 (base main 169e3fd)
Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-156-drive-cost-agent-lines

## Files
- scripts/drive-cost.py: AGENT_LINE, driver-pass skip, owners map from read_logs, owner arg to build_session, owner_tickets, render keeps agent sessions out of manager; header updated (Log lines read, rules 3, 4, 6, 7, Stdout).
- tests/acceptance/test_drive_cost.py: helpers agent_line, driver_pass; 8 new tests. Existing tests unchanged.
- CHANGELOG.md: Unreleased entry.

## Tests
- Acceptance file alone: `python3 -m unittest discover -s tests/acceptance -p test_drive_cost.py` -> 25 pass (17 existing unchanged + 8 new).
- `commands.unit`: 113 tests OK (36 skipped, discord.py absent). Full acceptance suite not run (acceptance-test's).
- Lint (bash -n, py_compile; shellcheck stage not run separately, no .sh changed): ok. No codegen/build set.
- Invariants encoded: driver pass adds no session/logged/manager run but counts as pass; agent: lines are not passes; stray or prefix-less lines ignored; agent session charged to its agent and exact `idPrefix-N` ticket else `-`; subagents keep own type/tickets; unattributed/missing rules for None, `cost=-`, no transcript; repeated id = one session, summed logged cost, first line wins; mixed log totals.

## Mutation checks
Ran in scratch `mutate-eng156` (provisioning: none needed, pure python; checkout.sh scratch only). tree-record before and after on the task checkout: hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f, empty status, identical. Each break reset (`git diff --exit-code` clean); scratch removed.
- remove driver skip (drive-cost.py read_logs): fails driver-pass, mixed, subagents, unattributed tests (driver looked up as transcript).
- driver skip but add cost 9.0 (double count): fails driver-pass, mixed, unattributed tests on `logged`.
- count agent line as pass: fails not-passes test and others on `passes`.
- last agent line wins instead of first (rejected alternative): fails repeated-id test.
- ticket via `re.match` prefix instead of fullmatch (rejected alternative): fails exact-ticket test.
- owner_tickets always `[]`: fails 5 ticket assertions.
- remove `not rec["agent_session"]` in render (manager run): fails 7 tests.
- agent session type `manager`: fails 6 tests.
- session search over whole head instead of after agent/id: fails stray-text test (`agent: implementer ENG-9 | session=a5`... and id-less line).
- logged cost overwritten instead of summed (existing line): initially unkilled because the repeated-id fixture had a cost-state; rewrote that test without cost-state; now fails it. Reset.
- An equivalent mutant (id optional in the regex) is unobservable since a missing session after the id also ignores the line; not kept.

## Doc claims
Header sentences in drive-cost.py, true by read_logs (AGENT_LINE, DRIVER_SESSION skip, owners.setdefault, sessions sum), build_session (own type from owner, owner_tickets), render (`agent_session`). Rules 3/4 now say W 0 goes to the session transcript's row (manager or the agent): split_costs parts[0]. CHANGELOG entry matches the diff.

## Other
- Pinned outputs: none beyond values computed in tests.
- Unverified assumptions added: none.
- Invariant "Merging stays gated": script calls no gh. Held.
- Out-of-scope: an `agent:` line naming agent `manager` would print a second `manager` row; left as is.
