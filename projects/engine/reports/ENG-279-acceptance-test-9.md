# ENG-279 acceptance-test report

Checkout: worktrees/eng-279-port-pr, tip 6bc38130e2ffbc72f770ae693aac0981d69225cd (unchanged, no commit made).

## Coverage assessment

The diff already adds `tests/acceptance/test_pr_model.py` (with `models/pr.json`) and extends `test_pr.py`. Together they cover every criterion observable through the `pr.py` boundary:

- every subcommand, usage errors, and exits 0 to 4
- the stub `next.py` argv and the `unsaved (next.py exit <c>)` line
- the draft-only `gh` log check
- `pr.sh` absent, and the `origin.commit` ancestor test
- the usage text naming `pr.py`

Per Load item 4 I wrote no duplicate tests, and no uncovered surface remained.

## Tests written

None. All criteria were already covered by the implementer's spec files.

## Run

I ran these in the task checkout:

- `test_pr`, `test_pr_model`, `test_rebases`, `test_allow_coverage`, `test_load_budget`: 207 tests, OK.
- `py_compile` of scripts and tests, `test_allow_coverage`, `test_load_budget`, and `migration-check.py` (the `commands.lint` parts that run here; the `.sh` loop is unaffected): OK.
- The harness ran. `commands.acceptanceSetup` is empty.

## Skipped tests

The `-v` run of `test_pr` and `test_pr_model` showed no skips.

## Mutation checks

None. I added no tests, rows, or assertions, so there is no checked unit. I created no scratch and made no break. The task checkout is untouched and `git status` is clean.

## Failures

None.

## Criteria not expressible

None. The reviewer-only comparison of `origin.commit` with the PR's base stays with review, as the ticket says.

## Verdict
verdict: PASS
tip: 6bc38130e2ffbc72f770ae693aac0981d69225cd
