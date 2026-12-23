# ENG-287 acceptance-test 9

Tip: f9cafbd7256edd628577ba4369123c9ed0680f72 (task checkout clean, no commit made).

## Tests written

None. The diff already adds `tests/acceptance/test_run_command.py`, `test_run_model.py` and `models/run.json`. Together they cover every criterion observable through the boundary: usage and missing dir, exit and stream passthrough, exported setup, failing setup, trailing comment, single-space join, same pid, `locate` failure code, `script_cmd("run")`, SIGPIPE, and pipefail. I added nothing, so no duplicate or new mutation unit exists.

## Run (through `run.sh`, `commands.acceptanceSetup` empty)

- `test_run*.py` (model and run_command): 227 tests, OK.
- `test_serve.py`: 5 tests, OK.
- `test_allow*.py` (including `test_allow_coverage.py`): 64 tests, OK.
- `test_fixture.py`: 24 tests, OK.
- `test_task_clones_migration.py`: 42 tests, OK.
- `test_load_budget.py`: 8 tests, OK.
- `test_checkout.py`: 169 tests, OK.

The harness ran. No test was skipped.

## Mutation checks

None were run: I added no passing test, row, case or assertion. The implementer's record for the existing tests was checked in review 8. No scratch checkout was created, so there is no `tree-record.py` output. The task checkout stayed clean (`git status --short` empty).

## Failures

None.

## Criteria not expressible

None.

## Verdict
verdict: PASS
tip: f9cafbd7256edd628577ba4369123c9ed0680f72
