# ENG-320 acceptance-test 9

- Branch `eng-320-rebase-awaiting-merge-failed`, reviewed tip 619896b1, new tip 28daecab52743335fda0d9578e2b6831c93b46a9.
- The implementer's specs (`test_reconcile.py`, `test_rebase.py`, `test_rebase_model.py`) already cover every criterion through the script boundary, so I left them as they are.

## Tests written

- `tests/acceptance/test_rebase.py` `CallerTest.test_behind_caller_refuses_an_awaiting_merge_row_whose_merge_failed_decline_belongs_to_another_pr`.
  - It pins criterion 4: the decline lookup is per PR.
  - Row "other number": row PR 7 with a `merge-failed` decline for #8. The test expects exit 4, `action: needs-you`, and unchanged refs.
  - Row "longer number sharing the prefix": row PR 7 with a `merge-failed` decline for #70. The same expectations apply.
  - The implementer's refusal table has no row for either case.

## Run

- Harness ran (`commands.acceptanceSetup` is empty). `python3 -m unittest test_reconcile test_rebase test_rebase_model` in `tests/acceptance`: 208 tests OK before my addition. The new test then passed alone.
- Lint: py_compile and `test_allow_coverage` OK.
- Skipped tests: none seen in this run.

## Mutation checks

Run in the scratch `mutate-ENG-320-at`. I committed the new test there, ran each break, reset it with `git checkout -- <file>`, and confirmed `git diff --exit-code`. No provisioning was needed (stdlib only).

- Break 1, `scripts/rebase.py` `merge_failed`: the latest decline of any PR 1..99 replaces the row's own PR (the "any PR" alternative). Row "other number" failed with `0 != 4 : pushed B ...`, and row "longer number sharing the prefix" failed the same way. Reset.
- Break 2, `scripts/declines.py:57`: the decline regex becomes `#%s\d* not auto-merged` (prefix match). Row "longer number sharing the prefix" failed. Reset.
- Every row of the new test is matched by a break that failed it on its own check.
- `tree-record.py` on the task checkout was taken before the scratch was created and again after the scratch was removed. Both outputs were ` M tests/acceptance/test_rebase.py` with hash `b097452c00fd9cabfe5b8f7bf794c10513de2ba5`, so they match.

## Failures

None.

## Criteria not expressible

None.

## Verdict
verdict: PASS
tip: 28daecab52743335fda0d9578e2b6831c93b46a9
