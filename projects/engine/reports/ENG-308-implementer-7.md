# ENG-308 implementer report 7 (rework 1)

Ticket ENG-308, branch eng-308-ci-lint-python, tip 35e445857e64adb43d4eb71e29bac7cc803349fb, checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-308-ci-lint-python (base origin/main 6fc2736e).

## Files touched
- `tests/acceptance/test_ci_lint.py`: `test_no_command_names_a_scripts_sh_path` now scans every line of `check_job(...)` with `scripts/\S*\.sh`, after asserting the job exists and holds `migrations/*.sh`. Nothing else changed (ci.yml, CLAUDE.md untouched since report 5).

## Rework checklist
- [x] test_ci_lint.py:54-56 whole-job scan with non-empty guard.
- [x] claim rows for :92 and :99 below.

## Tests
`python3 -m unittest discover -s tests/acceptance -p test_ci_lint.py`: 8 OK (no acceptanceSetup set). Pre-existing tests edited: none. Pinned outputs: none. Doc claims: none added.

## Mutation checks
`mutation-items.py` line: `at 35e445857e64adb43d4eb71e29bac7cc803349fb 113ca24af75dbdcf`. Breaks ran in scratch `mutate-ENG-308` (stdlib only, no provisioning), script /tmp/implementer-ENG-308/mutate.py, each reset with `git checkout -- <file>` and `git diff --exit-code`. tree-record of the task checkout before and after: empty status listing, hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f both times (match). Lines below :54 moved +2 against report 5; every break was re-run at this tip.

| item | break | alternative | failing line |
|---|---|---|---|
| tests/acceptance/test_ci_lint.py:46 | ci.yml `  check:` renamed `  lint:` | | tests/acceptance/test_ci_lint.py:46 |
| tests/acceptance/test_ci_lint.py:51 | ci.yml bash -n loop gets `scripts/*.sh` added | name `scripts/drive-loop.sh` on the shellcheck line instead of a glob | tests/acceptance/test_ci_lint.py:56 |
| claim tests/acceptance/test_ci_lint.py:51 no command in the check job names a scripts .sh path | ci.yml: step `run: bash scripts/drive-loop.sh --help` added to the check job (a non-lint command; 0 matches before, 1 after) | | tests/acceptance/test_ci_lint.py:56 |
| tests/acceptance/test_ci_lint.py:53 | `LINT_WORDS = ()` | | tests/acceptance/test_ci_lint.py:101 |
| tests/acceptance/test_ci_lint.py:54 | ci.yml `  check:` renamed `  lint:` (job is None) | | tests/acceptance/test_ci_lint.py:54 |
| tests/acceptance/test_ci_lint.py:55 | every `migrations/*.sh` in ci.yml becomes `migrations/0*.sh` | | tests/acceptance/test_ci_lint.py:55 |
| tests/acceptance/test_ci_lint.py:56 | `scripts/*.sh` added to bash -n; `scripts/drive-loop.sh` step added | | tests/acceptance/test_ci_lint.py:56 |
| tests/acceptance/test_ci_lint.py:58 | bash -n loop narrowed to `migrations/0*.sh`; shellcheck line removed | | tests/acceptance/test_ci_lint.py:62 |
| claim tests/acceptance/test_ci_lint.py:58 bash -n runs over migrations/*.sh | bash -n loop narrowed to `migrations/0*.sh` | | tests/acceptance/test_ci_lint.py:62 |
| claim tests/acceptance/test_ci_lint.py:58 shellcheck runs over migrations/*.sh | shellcheck line removed | | tests/acceptance/test_ci_lint.py:62 |
| tests/acceptance/test_ci_lint.py:61 | shellcheck line removed (row shellcheck) | | tests/acceptance/test_ci_lint.py:62 |
| tests/acceptance/test_ci_lint.py:62 | bash -n loop narrowed | | tests/acceptance/test_ci_lint.py:62 |
| tests/acceptance/test_ci_lint.py:66 | ci.yml py_compile loses `bot/*.py` | | tests/acceptance/test_ci_lint.py:70 |
| claim tests/acceptance/test_ci_lint.py:66 bot | drop `bot/*.py` | | tests/acceptance/test_ci_lint.py:70 |
| claim tests/acceptance/test_ci_lint.py:66 scripts | drop `scripts/*.py` | | tests/acceptance/test_ci_lint.py:70 |
| claim tests/acceptance/test_ci_lint.py:66 tests/acceptance | drop `tests/acceptance/*.py` | | tests/acceptance/test_ci_lint.py:70 |
| claim tests/acceptance/test_ci_lint.py:66 migrations | drop `migrations/*.py` | | tests/acceptance/test_ci_lint.py:70 |
| tests/acceptance/test_ci_lint.py:69 | drop `scripts/*.py` (row scripts) | | tests/acceptance/test_ci_lint.py:70 |
| tests/acceptance/test_ci_lint.py:70 | `py_compile` replaced by `compileall` | | tests/acceptance/test_ci_lint.py:70 |
| tests/acceptance/test_ci_lint.py:72 | remove the load_budget line | | tests/acceptance/test_ci_lint.py:76 |
| claim tests/acceptance/test_ci_lint.py:72 allow_coverage runs via unittest discover -s tests/acceptance -p | remove allow_coverage line | | tests/acceptance/test_ci_lint.py:76 |
| claim tests/acceptance/test_ci_lint.py:72 load_budget runs via unittest discover | remove load_budget line | | tests/acceptance/test_ci_lint.py:76 |
| tests/acceptance/test_ci_lint.py:75 | remove allow_coverage line (row allow_coverage) | | tests/acceptance/test_ci_lint.py:76 |
| tests/acceptance/test_ci_lint.py:76 | remove either prompt-test line | | tests/acceptance/test_ci_lint.py:76 |
| tests/acceptance/test_ci_lint.py:79 | migration-check added a second time to the check job | | tests/acceptance/test_ci_lint.py:82 |
| claim tests/acceptance/test_ci_lint.py:79 runs once (not zero) | Migration numbers step changed to `run: true` | | tests/acceptance/test_ci_lint.py:82 |
| claim tests/acceptance/test_ci_lint.py:79 runs once (not twice) | second `python3 scripts/migration-check.py` added | | tests/acceptance/test_ci_lint.py:82 |
| tests/acceptance/test_ci_lint.py:82 | same two breaks | | tests/acceptance/test_ci_lint.py:82 |
| tests/acceptance/test_ci_lint.py:86 | `botx/*.py` added to py_compile | | tests/acceptance/test_ci_lint.py:90 |
| claim tests/acceptance/test_ci_lint.py:86 every glob matches a file | `botx/*.py` added to py_compile | | tests/acceptance/test_ci_lint.py:90 |
| tests/acceptance/test_ci_lint.py:88 | every `migrations/*.sh` in ci.yml becomes `migrations/0*.sh` | | tests/acceptance/test_ci_lint.py:88 |
| tests/acceptance/test_ci_lint.py:89 | `migrations/*.py` dropped from py_compile | | tests/acceptance/test_ci_lint.py:89 |
| tests/acceptance/test_ci_lint.py:90 | `botx/*.py` added to py_compile | | tests/acceptance/test_ci_lint.py:90 |
| tests/acceptance/test_ci_lint.py:92 | `unmatched` returns `[]` | | tests/acceptance/test_ci_lint.py:95 |
| claim tests/acceptance/test_ci_lint.py:92 a glob with no file is reported | `unmatched` returns `[]` | | tests/acceptance/test_ci_lint.py:95 |
| tests/acceptance/test_ci_lint.py:94 | `tok.rstrip("y;")` mangles names | | tests/acceptance/test_ci_lint.py:94 |
| tests/acceptance/test_ci_lint.py:95 | `unmatched` returns `[]` | | tests/acceptance/test_ci_lint.py:95 |
| tests/acceptance/test_ci_lint.py:99 | `check_job` never stops at the next job | | tests/acceptance/test_ci_lint.py:101 |
| claim tests/acceptance/test_ci_lint.py:99 only the check job is read | `check_job` never stops at the next job (`not rest.startswith("   ")` -> `False`) | | tests/acceptance/test_ci_lint.py:101 |
| tests/acceptance/test_ci_lint.py:101 | `check_job` never stops at the next job | | tests/acceptance/test_ci_lint.py:101 |

Note: the `LINT_WORDS = ()` break fails first at :101 (lint_lines empties), so its row names that line.

## Codegen, build, lint
codegen and build unset. `py_compile` of the test file clean. Other lint stages unchanged since report 5.

## Invariant check
Unchanged from report 5; only a test file changed.

## Unverified assumptions added
None.

## Defects fixed / Out-of-scope findings
Defect fixed in code this ticket adds: the :54 scan was limited to lint lines; now whole job, covered by the drive-loop smoke break. Out-of-scope: none.

## Verdict
verdict: needs_review
tip: 35e445857e64adb43d4eb71e29bac7cc803349fb
