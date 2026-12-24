# ENG-322 acceptance-test report 10

Branch eng-322-next-py-answered-items, tested tip 8ac0a2b3, new tip bd5542887d60f8182a673bbe9ee636db0302f4ed.

## Tests written
- `tests/acceptance/test_next.py` `MergePickTest.test_unreadable_file_exit_ignores_an_answered_board_item`: criterion 4, an unreadable-file exit (bad `maxMergeRisk` value) with an answered board item still exits 1 with empty stdout.

The implementer's tests already cover every other criterion through the CLI, so I added nothing for them:
- Criteria 1 and 2: `test_answered_items_force_the_pick_and_are_named_on_why`, with rows for a gate-status row, continue, lean low-risk, and lean pass, and several ids named in sorted order.
- Criterion 3: `test_open_and_queued_items_leave_forced_and_why_alone`.
- The `merge` `then:` and `forced` rows, and the lean pass-for rows including several answered ids.
- Criterion 6: the property oracle in `test_next_property.py`.

## Run
Harness ran through run-command.py. `commands.acceptanceSetup` is empty.
- `test_next*.py`: 151 tests, OK, 2 skipped.
- `test_drive_loop*.py`: 256 tests, OK.
- Skips: `test_next_property.test_forced_pick_runs_unless_an_earlier_rule_fires` and `test_wait_exactly_when_blocked_and_nothing_moves`. Cause: the `hypothesis` package is absent. REPO.md `## Tooling gaps` names that as unavailable locally, and CI runs these tests. This is a permitted condition, not a blocker.

## Mutation checks
Run in scratch `mutate-ENG-322`, provisioned with no commands beyond `checkout.py scratch`. The scratch had no dependency install, since the repo has none, and I copied in the new test file.
- Break: `scripts/next.py:490`, `decide` returns a forced `run` pick when an answered item exists and the rule's pick is FAIL. This is the realistic wrong implementation, where forcing runs before the failure exit. Test: `test_unreadable_file_exit_ignores_an_answered_board_item`. Failed on its own assertion: `(0, 'pick: run\nwhy: route answer\nforced: yes\n')` against `(1, '')`. Reset with `git checkout`, `git diff --exit-code` clean, scratch removed.
- `tree-record.py` on the task checkout before and after: ` M tests/acceptance/test_next.py`, hash 828808915ee372a553e399fd9ded0d12d5a0402e. The two match.
- The implementer's existing tests were not re-mutated. Review-9 approved them.

## Lint
I ran `python3 -m py_compile` on `tests/acceptance/test_next.py` and `scripts/next.py`, and it passed. I did not run the full `commands.lint`. The change touches only a test file, and the drive-loop and next acceptance suites above pass.

## Failures
None.

## Criteria not expressible
None.

## Verdict
verdict: PASS
tip: bd5542887d60f8182a673bbe9ee636db0302f4ed
