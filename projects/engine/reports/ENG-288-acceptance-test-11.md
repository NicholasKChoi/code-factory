# ENG-288 acceptance-test 11

Branch `eng-288-port-serve`, tip `a14b5aa23765006b7a2a3c40d22c876e7bc4f44b`, base `origin/main`. Task checkout used, clean.

## Tests written

None. The diff already adds `tests/acceptance/test_serve.py` cases and `tests/acceptance/test_serve_model.py` with `models/serve.json`. Together they cover every ticket criterion observable through the CLI boundary: the model transitions (start, already running, foreign listener, early exit, timeout, blocked state dir, stop, status, usage), group kill, fast exit, captured pipes, log tail with `\r`, the `script_cmd` resolution, and `serve.sh` absent. Per Load item 4, none is duplicated or rewritten, and I found no uncovered criterion or surface.

## Run

One `run.sh` command in the task checkout (`acceptanceSetup` is empty):

- `test_serve*.py`: 62 tests, OK, 53.7s. That is 10 `test_serve.py` cases and 52 model transition tests (`sh` and `py` impls).
- `test_allow_coverage.py`: 20 tests, OK.
- `test_python_allow_rules_migration.py`: 17 tests, OK (frozen rule table, untouched).

No failures. Commit SHA: none, since no test was added. The harness ran.

## Skipped tests

None. The run printed no skips.

## Mutation checks

No test, row, claimed case, or assertion was added or changed by me, so there is nothing to break. No scratch checkout was created, so there is no `tree-record.py` pair. The implementer's and review's mutation records cover the existing tests (review 10, "Mutation record").

## Failures

None.

## Criteria not expressible in this harness

None.

## Verdict
verdict: PASS
tip: a14b5aa23765006b7a2a3c40d22c876e7bc4f44b
