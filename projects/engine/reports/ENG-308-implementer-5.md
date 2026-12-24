# ENG-308 implementer report 5

Ticket ENG-308, branch eng-308-ci-lint-python, tip 604a2b97f9615405e053cfaf5161f5d0d4c0ba82, checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-308-ci-lint-python (base origin/main 6fc2736e).

## Files touched
- `.github/workflows/ci.yml`: check job lint step now py_compile over bot, scripts, tests/acceptance, migrations, integrations; `bash -n` and `shellcheck -S warning` over `migrations/*.sh` only; runs the two prompt tests via `unittest discover -s tests/acceptance -p`; step renamed. "Migration numbers" step untouched.
- `CLAUDE.md`: the check-a-changed-script bullet rewritten.
- `tests/acceptance/test_ci_lint.py`: new, 8 tests.

## Tests
- `test_ci_lint.py`: 8 pass. Whole `commands.lint` sequence (bash -n, py_compile, shellcheck, allow_coverage, load_budget, migration-check) passes locally; `test_ci_*.py` (137) and `test_migration_check.py` (17) pass; `bot/tests` 163 OK (66 skipped, no discord.py). Single-file command for the new spec: `python3 -m unittest discover -s tests/acceptance -p test_ci_lint.py` (no `acceptanceSetup` set), result OK.
- Invariants encoded: no scripts/*.sh path in the check job; bash -n and shellcheck over migrations/*.sh; each py_compile target and each prompt test present; migration-check once; every glob matches a file.
- No pre-existing test edited. Pinned engine outputs: none.

## Doc claims
- CLAUDE.md "Check a changed Python script (`scripts/`, `bot/`, `tests/`, `migrations/*.py`) with `python3 -m py_compile`. ... CI runs these checks." true: ci.yml lint step py_compile line (bot, scripts, tests/acceptance, migrations) and migrations/*.sh lines. "A `migrations/*.sh` is frozen": per ticket scope.
- Comment/docstrings in the test describe helper behavior only.

## Mutation checks
`mutation-items.py` line: `at 604a2b97f9615405e053cfaf5161f5d0d4c0ba82 924a5f7c1d41844d`. Breaks ran in scratch `mutate-ENG-308` (stdlib only, no provisioning needed), script /tmp/implementer-ENG-308/mutate.py, each reset with `git checkout -- <file>` and `git diff --exit-code`. tree-record of the task checkout before and after: clean status listing (empty), hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f both times.

| item | break | alternative | failing line |
|---|---|---|---|
| tests/acceptance/test_ci_lint.py:46 | ci.yml `  check:` renamed `  lint:` | | tests/acceptance/test_ci_lint.py:46 |
| tests/acceptance/test_ci_lint.py:51 | ci.yml bash -n loop gets `scripts/*.sh` added | glob-only match: instead name `scripts/drive-loop.sh` on the shellcheck line | tests/acceptance/test_ci_lint.py:54 |
| tests/acceptance/test_ci_lint.py:53 | `LINT_WORDS = ()` | | tests/acceptance/test_ci_lint.py:53 |
| tests/acceptance/test_ci_lint.py:54 | `scripts/*.sh` added to bash -n; also `scripts/drive-loop.sh` added to shellcheck | | tests/acceptance/test_ci_lint.py:54 |
| tests/acceptance/test_ci_lint.py:56 | bash -n loop narrowed to `migrations/0*.sh`; shellcheck line removed | | tests/acceptance/test_ci_lint.py:60 |
| claim tests/acceptance/test_ci_lint.py:56 bash -n runs over migrations/*.sh | ci.yml bash -n loop narrowed to `migrations/0*.sh` | | tests/acceptance/test_ci_lint.py:60 |
| claim tests/acceptance/test_ci_lint.py:56 shellcheck runs over migrations/*.sh | ci.yml shellcheck line removed | | tests/acceptance/test_ci_lint.py:60 |
| tests/acceptance/test_ci_lint.py:59 | ci.yml shellcheck line removed (row command=shellcheck) | | tests/acceptance/test_ci_lint.py:60 |
| tests/acceptance/test_ci_lint.py:60 | ci.yml bash -n loop narrowed | | tests/acceptance/test_ci_lint.py:60 |
| tests/acceptance/test_ci_lint.py:64 | ci.yml py_compile loses `bot/*.py` | | tests/acceptance/test_ci_lint.py:68 |
| claim tests/acceptance/test_ci_lint.py:64 bot | drop `bot/*.py` | | tests/acceptance/test_ci_lint.py:68 |
| claim tests/acceptance/test_ci_lint.py:64 scripts | drop `scripts/*.py` | | tests/acceptance/test_ci_lint.py:68 |
| claim tests/acceptance/test_ci_lint.py:64 tests/acceptance | drop `tests/acceptance/*.py` | | tests/acceptance/test_ci_lint.py:68 |
| claim tests/acceptance/test_ci_lint.py:64 migrations | drop `migrations/*.py` | | tests/acceptance/test_ci_lint.py:68 |
| tests/acceptance/test_ci_lint.py:67 | drop `scripts/*.py` (row scripts) | | tests/acceptance/test_ci_lint.py:68 |
| tests/acceptance/test_ci_lint.py:68 | `py_compile` replaced by `compileall` | | tests/acceptance/test_ci_lint.py:68 |
| tests/acceptance/test_ci_lint.py:70 | remove the load_budget line | | tests/acceptance/test_ci_lint.py:74 |
| claim tests/acceptance/test_ci_lint.py:70 allow_coverage runs via unittest discover -s tests/acceptance -p | remove allow_coverage line | | tests/acceptance/test_ci_lint.py:74 |
| claim tests/acceptance/test_ci_lint.py:70 load_budget runs via unittest discover | remove load_budget line | | tests/acceptance/test_ci_lint.py:74 |
| tests/acceptance/test_ci_lint.py:73 | remove allow_coverage line (row allow_coverage) | | tests/acceptance/test_ci_lint.py:74 |
| tests/acceptance/test_ci_lint.py:74 | remove either prompt-test line | | tests/acceptance/test_ci_lint.py:74 |
| tests/acceptance/test_ci_lint.py:77 | migration-check added a second time to the check job | | tests/acceptance/test_ci_lint.py:80 |
| claim tests/acceptance/test_ci_lint.py:77 runs once (not zero) | Migration numbers step changed to `run: true` | | tests/acceptance/test_ci_lint.py:80 |
| claim tests/acceptance/test_ci_lint.py:77 runs once (not twice) | second `python3 scripts/migration-check.py` added | | tests/acceptance/test_ci_lint.py:80 |
| tests/acceptance/test_ci_lint.py:80 | same two breaks | | tests/acceptance/test_ci_lint.py:80 |
| tests/acceptance/test_ci_lint.py:84 | `botx/*.py` added to py_compile | | tests/acceptance/test_ci_lint.py:88 |
| claim tests/acceptance/test_ci_lint.py:84 every glob matches a file | `botx/*.py` added to py_compile | | tests/acceptance/test_ci_lint.py:88 |
| tests/acceptance/test_ci_lint.py:86 | every `migrations/*.sh` in ci.yml becomes `migrations/0*.sh` | | tests/acceptance/test_ci_lint.py:86 |
| tests/acceptance/test_ci_lint.py:87 | `migrations/*.py` dropped from py_compile | | tests/acceptance/test_ci_lint.py:87 |
| tests/acceptance/test_ci_lint.py:88 | `botx/*.py` added to py_compile | | tests/acceptance/test_ci_lint.py:88 |
| tests/acceptance/test_ci_lint.py:90 | `unmatched` returns `[]` | | tests/acceptance/test_ci_lint.py:93 |
| tests/acceptance/test_ci_lint.py:92 | `tok.rstrip("y;")` mangles names | | tests/acceptance/test_ci_lint.py:92 |
| tests/acceptance/test_ci_lint.py:93 | `unmatched` returns `[]` | | tests/acceptance/test_ci_lint.py:93 |
| tests/acceptance/test_ci_lint.py:97 | `check_job` never stops at the next job | | tests/acceptance/test_ci_lint.py:99 |
| tests/acceptance/test_ci_lint.py:99 | `check_job` never stops at the next job | | tests/acceptance/test_ci_lint.py:99 |

## Codegen, build, lint
codegen and build unset. Lint: `bash -n` over migrations/*.sh, py_compile, shellcheck (installed) all clean. Not run: the full acceptance suite (acceptance-test's) and `npx pyright` step (unchanged).

## Invariant check
Rules agree across agents: search over commands/agents found only generic `commands.lint` mentions. Plugin paths, state upgrades, bot, merge gating: untouched. One kept deviation from the ticket's list: `integrations/*/*.py` stays in the py_compile line (already at base; ticket says keep existing lines). Note: `commands.lint` in REPO.md is the On merge edit, not made here.

## Unverified assumptions added
None beyond the ticket's.

## Defects fixed / Out-of-scope findings
None. Known and accepted per ticket: `scripts/drive-loop.sh` is no longer checked by CI until it is ported.

## Verdict
verdict: needs_review
tip: 604a2b97f9615405e053cfaf5161f5d0d4c0ba82
