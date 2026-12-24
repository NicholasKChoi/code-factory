# ENG-308 implementer 9 (Rework 2)

Ticket ENG-308, branch eng-308-ci-lint-python, tip 19db62a92590ad499b1f51c1973b88a789486291, checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-308-ci-lint-python.

## Files touched
- tests/acceptance/test_ci_lint.py: `test_every_glob_in_the_job_matches_a_file` now reads `check_job(...)`, asserts it is not None, and takes `path_globs` from every line of the job (not `lint_lines`). The two `assertIn` lines and `assertEqual(unmatched(globs), [])` are kept.

Required-fixes checklist (Rework 2): the one item is done.

## Tests
`python3 -m unittest discover -s tests/acceptance -p test_ci_lint.py`: 8 run, 8 pass. The test encodes that every path glob in any `check` job line matches a repo file. No pre-existing test was edited. No acceptance spec was added; the file is a plain test.

## Doc claims
None added.

## Mutation checks

`mutation-items.py` line: `at 19db62a92590ad499b1f51c1973b88a789486291 0fb9c7b14c5054ad`.

Run in the `mutate-ENG-308` scratch (stdlib only, no provisioning; the committed task tip was checked out there). tree-record on the task checkout before and after (clean status, hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f) match. Scratch removed. Each break was reset with `git checkout --` and `git diff --exit-code`. The job-wide break at :55/:91 was run in a second scratch of the same tip after the first commit.

| item | break | failing line |
|------|-------|--------------|
| tests/acceptance/test_ci_lint.py:46 | ci.yml: rename job `check:` to `lint:` | tests/acceptance/test_ci_lint.py:46 |
| tests/acceptance/test_ci_lint.py:51 | rename `check:` to `lint:` | tests/acceptance/test_ci_lint.py:54 |
| tests/acceptance/test_ci_lint.py:54 | rename `check:` to `lint:` | tests/acceptance/test_ci_lint.py:54 |
| tests/acceptance/test_ci_lint.py:55 | ci.yml: remove the `bash -n` loop and the `shellcheck` line (no `migrations/*.sh` left) | tests/acceptance/test_ci_lint.py:55 |
| tests/acceptance/test_ci_lint.py:56 | ci.yml: add step `- run: bash scripts/drive-loop.sh --help` (match count 0 to 1) | tests/acceptance/test_ci_lint.py:56 |
| tests/acceptance/test_ci_lint.py:58 | remove the `bash -n` loop | tests/acceptance/test_ci_lint.py:62 |
| tests/acceptance/test_ci_lint.py:61 | remove the `bash -n` loop; separately remove the `shellcheck` line | tests/acceptance/test_ci_lint.py:62 |
| tests/acceptance/test_ci_lint.py:62 | remove the `bash -n` loop; separately the `shellcheck` line (rows command=bash -n, command=shellcheck -S warning) | tests/acceptance/test_ci_lint.py:62 |
| tests/acceptance/test_ci_lint.py:66 | drop `migrations/*.py` from py_compile | tests/acceptance/test_ci_lint.py:70 |
| tests/acceptance/test_ci_lint.py:69 | drop `migrations/*.py` from py_compile (row target=migrations/*.py) | tests/acceptance/test_ci_lint.py:70 |
| tests/acceptance/test_ci_lint.py:70 | drop `migrations/*.py` from py_compile | tests/acceptance/test_ci_lint.py:70 |
| tests/acceptance/test_ci_lint.py:72 | remove the `test_load_budget.py` line | tests/acceptance/test_ci_lint.py:76 |
| tests/acceptance/test_ci_lint.py:75 | remove `test_load_budget.py` line; separately `test_allow_coverage.py` line (one row each) | tests/acceptance/test_ci_lint.py:76 |
| tests/acceptance/test_ci_lint.py:76 | remove `test_load_budget.py` line; separately `test_allow_coverage.py` line | tests/acceptance/test_ci_lint.py:76 |
| tests/acceptance/test_ci_lint.py:79 | add a second `python3 scripts/migration-check.py` step | tests/acceptance/test_ci_lint.py:82 |
| tests/acceptance/test_ci_lint.py:82 | add a second `python3 scripts/migration-check.py` step | tests/acceptance/test_ci_lint.py:82 |
| tests/acceptance/test_ci_lint.py:86 | add `check` step `- run: ls nothing-here/*.py` | tests/acceptance/test_ci_lint.py:93 |
| tests/acceptance/test_ci_lint.py:89 | rename `check:` to `lint:` | tests/acceptance/test_ci_lint.py:89 |
| tests/acceptance/test_ci_lint.py:91 | remove `bash -n` loop and `shellcheck` line (no `migrations/*.sh` glob) | tests/acceptance/test_ci_lint.py:91 |
| tests/acceptance/test_ci_lint.py:92 | drop `migrations/*.py` from py_compile | tests/acceptance/test_ci_lint.py:92 |
| tests/acceptance/test_ci_lint.py:93 | add `check` step `- run: ls nothing-here/*.py`; `unmatched` goes `[]` to `['nothing-here/*.py']` | tests/acceptance/test_ci_lint.py:93 |
| tests/acceptance/test_ci_lint.py:95 | `unmatched` returns `[]` | tests/acceptance/test_ci_lint.py:98 |
| tests/acceptance/test_ci_lint.py:97 | `path_globs` drops the `nothing-here/*.py` token (returns only globs that exist) | tests/acceptance/test_ci_lint.py:97 |
| tests/acceptance/test_ci_lint.py:98 | `unmatched` returns `[]` | tests/acceptance/test_ci_lint.py:98 |
| tests/acceptance/test_ci_lint.py:102 | `check_job` never stops at the next job | tests/acceptance/test_ci_lint.py:104 |
| tests/acceptance/test_ci_lint.py:104 | `check_job` never stops at the next job | tests/acceptance/test_ci_lint.py:104 |
| claim tests/acceptance/test_ci_lint.py:56 no command in the check job | add step `- run: bash scripts/drive-loop.sh --help` (job-wide scan sees it; the lint-lines-only scan would not) | tests/acceptance/test_ci_lint.py:56 |
| claim tests/acceptance/test_ci_lint.py:86 every glob in the job matches a file | add step `- run: ls nothing-here/*.py`; `unmatched(globs)` goes `[]` to `['nothing-here/*.py']` | tests/acceptance/test_ci_lint.py:93 |
| claim tests/acceptance/test_ci_lint.py:95 a glob with no file is reported | `unmatched` returns `[]` | tests/acceptance/test_ci_lint.py:98 |
| claim tests/acceptance/test_ci_lint.py:102 only the check job is read | `check_job` never stops at the next job | tests/acceptance/test_ci_lint.py:104 |

## Build, lint
No codegen or build for this change. `py_compile` of the test file passes. Full `commands.lint` and `commands.unit` were not re-run in this pass (test-only edit of one file).

## Invariant check
Upheld; only a test file changed.

## Unverified assumptions added
None.

## Defects fixed
The glob test read only lint-word lines, so a glob on any other line of the check job went unchecked; it now reads the whole job (test_ci_lint.py:86).

## Out-of-scope findings
None.

## Verdict
verdict: needs_review
tip: 19db62a92590ad499b1f51c1973b88a789486291
