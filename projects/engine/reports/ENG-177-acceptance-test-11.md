# ENG-177 acceptance-test report 11

Checkout: `worktrees/eng-177-cut-ci-time`, tip 70d08151970fc6a0000848254f138bec40279ce1.

## Tests written

None. The diff already adds `tests/acceptance/test_ci_shard.py` (6 tests), which covers criteria 1-6 and 9:

- shard cover for every count
- an added file lands in exactly one shard
- invalid-argument rows
- a listed module runs under the workflow's unittest invocation
- the matrix-derived shard call
- the concurrency group and `cancel-in-progress` condition

I did not duplicate or rewrite it. Criterion 10 holds because no pre-existing test file is edited. No commit was made, and the tip is unchanged.

## Run

- `test_ci_shard.py` alone (`discover -s tests/acceptance -p test_ci_shard.py`): 6 tests, OK.
- Full `commands.acceptance` (`python3 -m unittest discover -s tests/acceptance`): 890 tests, OK, 539 s.
- Lint: the `bash -n`, `py_compile`, and shellcheck-if-present steps of `commands.lint` ran clean. I ran them directly. The run.sh wrapper call printed nothing.
- The task checkout's `git status` is clean after the runs.

## Mutation checks

I added or changed no test, row, or assertion, so there is nothing to mutate and no `mutate-` scratch was created. Implementer report 9 records the breaks for the existing rows, and review 10 checked that each row has a failing break of its own. I ran none.

## Failures

None.

## Not expressible in this harness

- Criteria 7 and 8 (live cancellation behavior, per-shard durations) need the pushed PR's runs. They are left for after the PR opens, as instructed.

## Verdict
verdict: PASS
tip: 70d08151970fc6a0000848254f138bec40279ce1
