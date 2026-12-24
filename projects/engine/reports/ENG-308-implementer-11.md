# ENG-308 implementer 11 (Rework 3)

Ticket ENG-308, branch eng-308-ci-lint-python, tip fa88391e24ad184d22dcd7318393008f8bf8dd91, checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-308-ci-lint-python.

## Files touched
- tests/acceptance/test_ci_lint.py: new helper `read_check_job()` (opens `WORKFLOW`, calls `check_job`, asserts not None with "ci.yml has no check job", returns the job lines); `load()` returns `lint_lines(read_check_job())`; `test_no_command_names_a_scripts_sh_path`, `test_migration_check_runs_once_in_the_job`, and `test_every_glob_in_the_job_matches_a_file` call it instead of repeating the open/check_job/assertIsNotNone setup. Every later assertion is unchanged.

Required-fixes checklist (Rework 3): the one item is done.

## Tests
`python3 -m unittest discover -s tests/acceptance -p test_ci_lint.py`: 8 run, 8 pass. No pre-existing test edited. No acceptance spec added.

## Doc claims
None added.

## Mutation checks

`mutation-items.py` line: `at fa88391e24ad184d22dcd7318393008f8bf8dd91 f0b6111fae2f5d64`.

Run in the `mutate-ENG-308` scratch (stdlib only, no provisioning) with a script that applies each break, runs `test_ci_lint.py`, and resets with `git checkout`/`git diff --exit-code`. tree-record on the task checkout before and after: clean status, hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f both times (match). Scratch removed. Breaks that delete test-file lines shift the traceback; failing lines below are the original-file lines.

| item | break | failing line |
|------|-------|--------------|
| tests/acceptance/test_ci_lint.py:46 | ci.yml: rename job `check:` to `lint:` | tests/acceptance/test_ci_lint.py:46 |
| tests/acceptance/test_ci_lint.py:55 | ci.yml: add step `- run: bash scripts/drive-loop.sh --help` | tests/acceptance/test_ci_lint.py:58 |
| tests/acceptance/test_ci_lint.py:57 | ci.yml: remove `bash -n` and `shellcheck` lines (no `migrations/*.sh`) | tests/acceptance/test_ci_lint.py:57 |
| tests/acceptance/test_ci_lint.py:58 | ci.yml: add step `- run: bash scripts/drive-loop.sh --help` (match count 0 to 1) | tests/acceptance/test_ci_lint.py:58 |
| tests/acceptance/test_ci_lint.py:60 | ci.yml: remove the `bash -n` line; separately the `shellcheck` line | tests/acceptance/test_ci_lint.py:64 |
| tests/acceptance/test_ci_lint.py:63 | ci.yml: remove the `bash -n` line (row command=bash -n); separately `shellcheck` (row command=shellcheck -S warning) | tests/acceptance/test_ci_lint.py:64 |
| tests/acceptance/test_ci_lint.py:64 | ci.yml: remove the `bash -n` line; separately the `shellcheck` line | tests/acceptance/test_ci_lint.py:64 |
| tests/acceptance/test_ci_lint.py:68 | ci.yml: drop ` migrations/*.py` from py_compile | tests/acceptance/test_ci_lint.py:72 |
| tests/acceptance/test_ci_lint.py:71 | ci.yml: drop ` migrations/*.py` from py_compile (row target=migrations/*.py) | tests/acceptance/test_ci_lint.py:72 |
| tests/acceptance/test_ci_lint.py:72 | ci.yml: drop ` migrations/*.py` from py_compile | tests/acceptance/test_ci_lint.py:72 |
| tests/acceptance/test_ci_lint.py:74 | ci.yml: remove the `test_load_budget.py` line | tests/acceptance/test_ci_lint.py:78 |
| tests/acceptance/test_ci_lint.py:77 | ci.yml: remove the `test_load_budget.py` line; separately `test_allow_coverage.py` (one row each) | tests/acceptance/test_ci_lint.py:78 |
| tests/acceptance/test_ci_lint.py:78 | ci.yml: remove the `test_load_budget.py` line; separately `test_allow_coverage.py` | tests/acceptance/test_ci_lint.py:78 |
| tests/acceptance/test_ci_lint.py:81 | ci.yml: add a second `python3 scripts/migration-check.py` step | tests/acceptance/test_ci_lint.py:83 |
| tests/acceptance/test_ci_lint.py:83 | ci.yml: add a second `python3 scripts/migration-check.py` step | tests/acceptance/test_ci_lint.py:83 |
| tests/acceptance/test_ci_lint.py:87 | ci.yml: add step `- run: ls nothing-here/*.py` | tests/acceptance/test_ci_lint.py:91 |
| tests/acceptance/test_ci_lint.py:89 | ci.yml: remove `bash -n` and `shellcheck` lines | tests/acceptance/test_ci_lint.py:89 |
| tests/acceptance/test_ci_lint.py:90 | ci.yml: drop ` migrations/*.py` from py_compile | tests/acceptance/test_ci_lint.py:90 |
| tests/acceptance/test_ci_lint.py:91 | ci.yml: add step `- run: ls nothing-here/*.py`; `unmatched(globs)` goes `[]` to `['nothing-here/*.py']` | tests/acceptance/test_ci_lint.py:91 |
| tests/acceptance/test_ci_lint.py:93 | `unmatched` returns `[]` | tests/acceptance/test_ci_lint.py:96 |
| tests/acceptance/test_ci_lint.py:95 | `path_globs` drops the `nothing-here/*.py` token | tests/acceptance/test_ci_lint.py:95 |
| tests/acceptance/test_ci_lint.py:96 | `unmatched` returns `[]` | tests/acceptance/test_ci_lint.py:96 |
| tests/acceptance/test_ci_lint.py:100 | `check_job` never stops at the next job | tests/acceptance/test_ci_lint.py:102 |
| tests/acceptance/test_ci_lint.py:102 | `check_job` never stops at the next job | tests/acceptance/test_ci_lint.py:102 |
| claim tests/acceptance/test_ci_lint.py:55 no command in the check job names a scripts/*.sh path | add step `- run: bash scripts/drive-loop.sh --help` (job-wide scan sees it) | tests/acceptance/test_ci_lint.py:58 |
| claim tests/acceptance/test_ci_lint.py:87 every glob in the job matches a file | add step `- run: ls nothing-here/*.py` | tests/acceptance/test_ci_lint.py:91 |
| claim tests/acceptance/test_ci_lint.py:93 a glob with no file is reported | `unmatched` returns `[]` | tests/acceptance/test_ci_lint.py:96 |
| claim tests/acceptance/test_ci_lint.py:100 only the check job is read | `check_job` never stops at the next job | tests/acceptance/test_ci_lint.py:102 |

The :46 row: with the `check:` job renamed, all six tests that call `read_check_job()` fail at its assertion (line 46).

## Build, lint
No codegen or build. `py_compile` of the test file passes. Full `commands.lint` and `commands.unit` not re-run (test-only refactor of one file).

## Invariant check
Upheld; only a test file changed.

## Unverified assumptions added
None.

## Defects fixed
None.

## Out-of-scope findings
None.

## Verdict
verdict: needs_review
tip: fa88391e24ad184d22dcd7318393008f8bf8dd91
