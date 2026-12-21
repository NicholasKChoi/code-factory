# ENG-250 acceptance-test report (11)

Branch `eng-250-batch-py-batch-gate-step-1`, tip `3c2564a0dbc1fe39b2fcfc5b463820e76d0bde43`, checkout `$FACTORY_DIR/worktrees/eng-250-batch-py-batch-gate-step-1` (clean, no commit made).

## Tests written

None. The implementer's `tests/acceptance/test_batch.py` (13 tests, on `ScratchCase`, test-local `gh` stub that records arguments) already pins every criterion observable through the `scripts/batch.py` boundary. I read each test against the criteria and found no uncovered one, so I added nothing:

- `OrderTest.test_fills_only_absent_open_heads_of_candidates_and_their_dependencies`: fill rules (absent only, OPEN only, non-candidate dependency, other checkpoint keys kept, stderr line for MERGED and failing gh, exit 0).
- `OrderTest.test_sync_lines_are_bottom_up_with_dep_ids_through_candidates_only`: sync line order, dep ids through candidates only, transitive chain.
- `OrderTest.test_group_without_candidates_prints_none`.
- `OrderTest.test_unwritable_record_stops_before_gh`: exit 2, empty stdout, zero gh calls, `members` then exits 2.
- `OrderTest.test_gh_is_only_asked_for_heads_and_no_ref_moves`: gh called only as `pr view <n> --repo <r> --json headRefOid,state`, task checkout refs unmoved.
- `MembersTest.test_design_sample_stack`: both variants of the design sample, all lines.
- `MembersTest.test_decision_table`: 19 rows (new, update, skip, each leave reason, one shared base-only line, base choice).
- `MembersTest.test_stopped_task_and_its_dependents_leave`, `test_missing_checkout_is_stopped`.
- `MembersTest.test_hand_off_check`: omitted id, both flags, non-sync id, synced above stopped, stale record, missing record, accepted skipped line.
- `MembersTest.test_own_commit_check`: rewritten, dropped, added, replay, same-head, no origin ref, no checkout.
- `MembersTest.test_repeat_call_is_stable_and_writes_nothing`.
- `MembersTest.test_unreadable_state_and_cycles_are_exit_2`: cycle, graph, checkpoint, REPO.md.

## Run

One run from the task checkout, `commands.acceptanceSetup` empty so no setup:
`python3 -m unittest discover -s tests/acceptance -p 'test_batch*.py'` ran 16 tests (13 in `test_batch.py`, 3 existing `test_batch_risk.py` tests for the neighboring `batch-risk.sh`): OK, 0 failures.
`test_load_budget.py` (4 tests) and `test_allow_coverage.py` (19 tests): OK.
The harness ran for real. Nothing was provisioned or committed.

## Skipped tests

None.

## Mutation checks

I added no test, row, claimed case, or assertion, and changed none, so there is nothing of mine to break. No `mutate-<id>` scratch was created. The task checkout's `git status --short` was empty before and after my runs. The implementer's own break-by-break record (`ENG-250-implementer-9.md`, Mutation checks) covers the spec file.

## Failures

None.

## Criteria not expressible in this harness

The prose criteria (`manage.md` step 1 text, doc sites) are review's. No test asserts command wording, per CLAUDE.md.

## Verdict

verdict: PASS
tip: 3c2564a0dbc1fe39b2fcfc5b463820e76d0bde43
