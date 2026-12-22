# ENG-285 acceptance-test 5

- Branch: eng-285-port-babysit-start, tip e22e77cca13be6390a0ca12998e00f32ea7a0453 (no commit by me)
- Checkout: $FACTORY_DIR/worktrees/eng-285-port-babysit-start, clean status

## Tests written

None. The diff already adds the specs for every criterion, and I did not duplicate or rewrite them:
- `tests/acceptance/test_babysit_start_model.py` with `models/babysit-start.json`: model transitions (callers, `babysit` false, `--in-flight`, head mismatch, exit-1 reads, exit-2 usage, ordering, no writes).
- `tests/acceptance/test_babysit_start_graph.py`: resolver from a scratch plugin dir holding only `graph.py`, and the `graph.py` failure message.
- `tests/acceptance/test_rebases.py`: the `issue:` and `needs-you:` lines name `babysit-start.py`.
- `tests/acceptance/test_babysit_start.py`: pre-existing assertions run against the `.py`.

I found no criterion or public surface they leave uncovered.

## Run

One `run.sh` command per pattern, run in the task checkout (`commands.acceptanceSetup` is empty):
- `test_babysit_start*.py` (all three files): 214 tests, OK
- `test_rebases.py`: 18 tests, OK
- `test_plugin_callers.py`: 3 tests, OK
- `test_allow_coverage.py`: 20 tests, OK
- `test_load_budget.py`: 8 tests, OK

All passed, and the harness ran.

## Skipped tests

None. Every run ended `OK` with no skip count.

## Mutation checks

None run. I added no test, row, case, or assertion, and changed none, so no item is subject to a break. The review's mutation record (review 4) covers the implementer's items. The task checkout was not edited and no scratch was created, so there is no `tree-record.py` pair.

## Failures

None.

## Criteria not expressible

None.

## Verdict
verdict: PASS
tip: e22e77cca13be6390a0ca12998e00f32ea7a0453
