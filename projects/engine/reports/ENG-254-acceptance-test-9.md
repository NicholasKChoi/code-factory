# ENG-254 acceptance-test 9

- Branch eng-254-rework-py-append, tip eb1327be7a03c33d477d34c80efd0c7f208bb4e2, task checkout reused, clean.

## Tests written

None. The diff already adds `tests/acceptance/test_rework.py` (16 cases) and a case in `tests/acceptance/test_run_pass.py`. Together they cover every criterion observable through the CLI and driver boundary: N from headings not `reworkCount` and fences, Source line and passed tips, suite group copy, `criterion:` rewrites and past-the-list refusal, `--text` and flag agreement, unparsed (exit 2), non-bounce word and no fixes (exit 3), missing ticket or row (exit 2), lint error (exit 4), and single row set per driver bounce. I found no uncovered behavior, so I added nothing and committed nothing.

## Run

The harness ran (`commands.acceptanceSetup` is empty):
- `test_rework.py`: 16 tests, all OK.
- `test_run_pass.py`: 116 tests, all OK.
- `test_allow_coverage.py`: 19 OK. `test_load_budget.py`: 4 OK.

Commit SHA: none made. Tip is unchanged.

## Skipped tests

None.

## Mutation checks

No test, row, or assertion was added or changed by me, so no break was made and no scratch was created. The implementer's mutation record for the spec files was verified by review 8 (`mutation-items.sh check` exit 0). The task checkout is unchanged (`git status` clean).

## Failures

None.

## Criteria not expressible in this harness

The `manage.md` prose criterion (item 10) is a prompt-reading criterion for review, not a behavior this harness can assert. `test_allow_coverage.py` and `test_load_budget.py` pass.

## Verdict
verdict: PASS
tip: eb1327be7a03c33d477d34c80efd0c7f208bb4e2
