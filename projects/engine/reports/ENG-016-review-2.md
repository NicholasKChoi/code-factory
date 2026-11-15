# ENG-016 review 2 (delta mode)

Verdict: APPROVE
Branch: eng-016-checkout-sh-prefix-git-errors, tip 6c43d70, delta from 6bb2f97. Only CHANGELOG.md and tests/acceptance/test_checkout.py changed; scripts/checkout.sh is untouched.

## Required fixes
1. Fold the repeated tests into one table: landed. `test_failing_reads_print_only_prefixed_lines` holds one row per call (status, diff, ls-files tracked, ls-files others, cherry) as (name, setup, pattern, exit code), each in a `subTest`. The shared tail runs once in the loop: noisy_git, task, assert_exit when a code is given, assert_raw_prefixed. The branch-listing test merged into the clone-ref-steps table, which now covers update-ref `--stdin`, for-each-ref delete, and the branch listing. The git_q table, merge-base and symbolic-ref probe tests, and convert test are untouched. Each row's status, diff, ls-files and cherry patterns still match the same git call as before, and each setup is the old test's setup.
2. Stray CHANGELOG blank line: removed; bullets are contiguous.

## Blocking findings
None.

## Checks
- Every row asserts the prefixed raw line, and the exit code where the earlier test did (ls-files tracked had none; unchanged). `co` still checks every stderr line.
- The noisy wrapper persists between rows, but each row's first `task` creates a fresh branch clone, and the patterns (status, diff -z, ls-files, cherry) are reuse-path reads. By reading, the row-setup calls do not match them: `cherry-pick` does not match " cherry " because of the trailing space. This is a reading judgment, not a run.
- `bash -n` and `py_compile` clean. No acceptance tests run (gate rule).
- Test files diffed across the branch: nothing deleted or weakened outside the folded tests; the folded assertions are retained.

## Acceptance criteria
Criteria 1, 2, 4, 5, 6, 7 unchanged from review 1 (pass). Criterion 3 (one table, one row per audited call): now pass.

## Non-blocking notes
Review 1 notes 2-5 stand (on_err stale git_call hardening; untracked_hit fail-closed; no base regression record).

## Coverage
Delta diff 6bb2f97..6c43d70 plus the full-branch test diff for the table. The scratch checkout is removed.
