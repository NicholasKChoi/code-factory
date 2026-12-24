# ENG-317 acceptance-test 4

Branch eng-317-upgrade-plan-fail-closed, tip 5afb52fa02abe345125d6f2b3d47f4c3269308a5.

## Tests written

None. The diff's own spec files already cover every criterion through the script's CLI boundary, so I added no duplicates and committed nothing.

- Criterion 1 (non-object status line exits 2, message and line on stderr, no migration on stdout): the message table rows in `tests/acceptance/test_upgrade_plan.py` for `[1]`, `1`, `null` and `"text"`, plus the model transition `plan-status-line-not-object`.
- Criterion 2 (a non-object line after a holder line exits 2, not 4): `test_a_status_line_that_is_not_an_object_after_a_holder_exits_2_not_4`.
- Criterion 3 (an unreadable migration exits 2, names the file, prints no migration line, none for earlier ones): `test_a_listed_migration_that_cannot_be_read_exits_2_naming_it_and_lists_no_migration` (001-a.md is listed before the directory 002-d.md) and the model transition `plan-migration-unreadable`.
- Criterion 4 (readable migrations unchanged): the existing `stop`, missing-line and guard exit-4 tests in `test_upgrade_plan.py` and the pending-stop and guard states in the model.
- Criterion 5 (model and existing tests pass): confirmed below.

## Run

I ran `python3 -m unittest discover -s tests/acceptance -p 'test_upgrade_plan*.py' -v` through `run-command.py` in the task checkout. `commands.acceptanceSetup` is empty. The result was 56 tests, all OK, in 7.3s, so the harness ran. The task checkout stayed clean.

## Skipped tests

None. A grep of the verbose output for "skip" found no match.

## Mutation checks

I added no test, row or assertion, so there is nothing of mine to break. The review (`ENG-317-review-3.md`) already ran breaks against this tip for the implementer's items. They restore the base code paths for the non-object line and the unreadable migration, and each fails on its own assertion. I ran no scratch checkout, so there is no `tree-record.py` pair.

## Failures

None.

## Criteria not expressible in this harness

None.

## Verdict
verdict: PASS
tip: 5afb52fa02abe345125d6f2b3d47f4c3269308a5
