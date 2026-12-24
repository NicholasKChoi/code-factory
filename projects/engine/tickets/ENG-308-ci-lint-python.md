# ENG-308: CI lint covers ported Python scripts and only the frozen shell migrations

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M7
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents, Plugin paths stay portable (Paths include `commands/**`; the search over `commands/` finds only generic `commands.lint` mentions and nothing there changes); State upgrades are never skipped (Paths include `migrations/**`; the lint now compiles `migrations/*.py` and still checks `migrations/*.sh`, and no migration changes); No owner answer is lost (Paths include `bot/**`; `bot/*.py` is compiled as before); Merging stays gated (Paths include `scripts/**`; only the CI glob changes)
- **Unverified assumptions**: the CI `check` job's `python3` is the 3.12 `actions/setup-python` interpreter and `shellcheck` is on the `ubuntu-latest` image (the base lint step already relies on both); `python3 -m py_compile` given a glob that matches no file receives the literal pattern and fails, which is why every glob in the lint commands must match a file; a bash glob in `for f in migrations/*.sh` and `shellcheck migrations/*.sh` expands to every `.sh` file under `migrations/` (a frozen set, at least one of which exists) on the CI checkout
- **LOC estimate**: 20 (`ci.yml` lint step about 8 lines, CLAUDE.md about 4 lines; `tests/acceptance/test_ci_lint.py` excluded)
- **Depends on**: ENG-264, ENG-266, ENG-268, ENG-269, ENG-270, ENG-271, ENG-272, ENG-273, ENG-274, ENG-275, ENG-276, ENG-277, ENG-278, ENG-279, ENG-280, ENG-281, ENG-283, ENG-284, ENG-285, ENG-286, ENG-287, ENG-288, ENG-289, ENG-290, ENG-291, ENG-292, ENG-293, ENG-294, ENG-295, ENG-296, ENG-297, ENG-298, ENG-299, ENG-300, ENG-301, ENG-302, ENG-303, ENG-304, ENG-305, ENG-306
- **On merge**: REPO.md commands.lint: `for f in migrations/*.sh; do bash -n "$f" || exit 1; done && python3 -m py_compile bot/*.py scripts/*.py tests/acceptance/*.py migrations/*.py && if command -v shellcheck >/dev/null 2>&1; then shellcheck -S warning migrations/*.sh; else echo "shellcheck not found; skipped"; fi && python3 -m unittest discover -s tests/acceptance -p test_allow_coverage.py && python3 -m unittest discover -s tests/acceptance -p test_load_budget.py && python3 scripts/migration-check.py`
- **Source**: M7.4; `design/M7.md` Behavior and Testing rows for M7.4 and the "Lint for ported scripts is `py_compile` only" decision; `plans/M7.md` row AR and Design question 11

## Context

CI's lint step runs `bash -n` and `shellcheck` over `scripts/*.sh` and `migrations/*.sh`, and `py_compile` over `bot/`, `scripts/`, and `tests/acceptance/`. M7 deletes every `scripts/*.sh`, so once the last port merges the `scripts/*.sh` glob matches nothing and the check job goes red. This ticket changes lint to its end state while `drive-loop.sh` is the only `.sh` left in `scripts/`, so the last port's PR never meets an empty glob, and it moves CLAUDE.md's "check a changed script" line and the repo's `commands.lint` to the same commands.

## Scope

The sibling tickets listed in Depends on are read as their end state: the ports have deleted their `scripts/*.sh`, ENG-264 set `fetch-depth: 0` on both `actions/checkout` steps, ENG-268 added the first `migrations/*.py` (so that glob matches a file), ENG-297 moved the "Migration numbers" step to `python3 scripts/migration-check.py`, and ENG-298 changed CLAUDE.md's run instruction for the whole acceptance suite. Edit around those and keep their lines.

1. **`.github/workflows/ci.yml`, job `check`.** The lint commands become:
   - `bash -n` over each `migrations/*.sh` and `shellcheck -S warning migrations/*.sh` (every frozen shell migration; at least one exists). No command in the job names a `scripts/*.sh` glob.
   - `python3 -m py_compile` over `bot/*.py`, `scripts/*.py`, `tests/acceptance/*.py`, and `migrations/*.py`.
   - The two prompt tests, `test_allow_coverage.py` and `test_load_budget.py`, each run as `python3 -m unittest discover -s tests/acceptance -p <file>`, so the job runs what `commands.lint` runs (they also run in the acceptance shards; the duplicate is intended).
   - `python3 scripts/migration-check.py`, which ENG-297 already put in the "Migration numbers" step: it stays in that step, which keeps its name, and runs exactly once in the job (respec 1). ENG-297's test in `test_migration_check.py` asserts that step runs it.
   - Step names stay accurate (the lint step's name currently lists `bash -n, shellcheck, py_compile`).
   - Every path glob in these commands matches at least one tracked file in the repo, since an unmatched glob reaches `py_compile` or `shellcheck` as a literal and fails.
2. **`CLAUDE.md`, the bullet that says "Check a changed script with `bash -n` and `shellcheck -S warning` (CI runs both)".** It states the checks for what exists after M7: a changed Python script (`scripts/`, `bot/`, `tests/`, `migrations/*.py`) is checked with `python3 -m py_compile`, a changed `migrations/*.sh` is not edited (frozen; if one must change, `bash -n` and `shellcheck -S warning`), and the bullet still says CI runs the same checks and that a changed script is also run in a scratch repo under `$TMPDIR` and, when it has cases in `tests/acceptance/`, by `commands.acceptance`. Leave the other CLAUDE.md bullets as ENG-298 leaves them.
3. **New `tests/acceptance/test_ci_lint.py`** reading `.github/workflows/ci.yml` (the criteria below). It parses the `check` job's `run:` text, expands each path glob it finds in the lint commands against the repo (`PLUGIN_ROOT` from `fixture`), and follows the nearest existing test that reads `ci.yml` (`test_ci_shard.py`) for the workflow-reading helpers.
4. **Docs and comments made untrue** (searched `commands/`, `agents/`, `pipelines/`, `references/`, `docs/`, `README.md`, `templates/`, `bot/`, `hooks/`, `scripts/`, `tests/`, `.github/`, `CLAUDE.md` for `shellcheck`, `bash -n`, `py_compile`, and `commands.lint`): only `ci.yml` and the CLAUDE.md bullet above name the lint commands. The other hits (`agents/acceptance-test.md`, `agents/discovery.md`, `agents/docs.md`, `agents/review.md`, `commands/init.md`) name `commands.lint` generically and stay true. Re-run the search when implementing and edit any other site that states the old commands.
5. **Existing tests** (searched `tests/acceptance/` and `bot/tests/` for `ci.yml`, `commands.lint`, and the lint commands): `test_ci_shard.py` reads `ci.yml` for the acceptance shard call only and is unaffected; no test pins the lint step's text. `test_migration_check.py` (as ENG-297 leaves it) also reads `ci.yml` for the "Migration numbers" step and must stay green with its assertions unchanged (respec 1). The implementer lists any test it edits.

**Out of scope:** the `fetch-depth` lines and the acceptance job (ENG-264); porting any script; deleting `drive-loop.sh` (the last port); the REPO.md edit itself (it is under On merge); `hooks/` TypeScript checks; adding pyflakes or any third-party linter (the design rejected it); any change to `migrations/*.sh`, `migrations/*.md`, or the model JSON files. Known and accepted: while `drive-loop.sh` is the only shell script left, CI does not `bash -n` or `shellcheck` it (the design's glob guard trades that for a green last-port PR).

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] No command in the `check` job of `ci.yml` names a `scripts/*.sh` glob or any `scripts/` path with a `.sh` extension, and `bash -n` and `shellcheck -S warning` are each run over `migrations/*.sh`. At the base both run over `scripts/*.sh` too. (`test_ci_lint.py`; the test fails if the glob is added back)
- [ ] The `check` job runs `py_compile` over `bot/`, `scripts/`, `tests/acceptance/`, and `migrations/` Python files, runs `test_allow_coverage.py` and `test_load_budget.py` through `unittest discover -s tests/acceptance -p`, and runs `python3 scripts/migration-check.py` exactly once. At the base the job has no `migrations/*.py` compile and no prompt-test run. (`test_ci_lint.py`; one case per command, each failing when only that command is removed)
- [ ] Every path glob in the job's lint commands (the `py_compile` arguments, `migrations/*.sh`) matches at least one file in the repo, so no command in the job receives an unmatched literal. The test fails when a glob of the job matches nothing (for example a re-added `scripts/*.sh` once the last shell script is gone, or `migrations/*.py` with no `.py` migration). (`test_ci_lint.py`)
- [ ] The CLAUDE.md bullet no longer tells the contributor to run `bash -n` and `shellcheck` over a changed script in general: it names `py_compile` for a changed Python script and `bash -n` plus `shellcheck -S warning` only for `migrations/*.sh`, and it still says CI runs these checks. (review reads this; the wording is CLAUDE.md prose no test can run)
- [ ] `commands.lint`, `test_ci_shard.py`, the load-budget test, and the allow-coverage test pass, and no existing test changes an assertion.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-12-22

- Underspecified: a hand-counted migration total (19, actually 12 at the base) and an option to fold `migration-check.py` into the lint step, which would break the ENG-297 test.
- Changed: the count became a rule; `migration-check.py` stays in the "Migration numbers" step; Scope 5 names `test_migration_check.py`.
- Branch work: none exists.

## Rework 1 - 2026-12-23 (review)
Source: reports/ENG-308-review-6.md; passed tips: none; bounced tip: 604a2b97f9615405e053cfaf5161f5d0d4c0ba82

### Required fixes
- [ ] tests/acceptance/test_ci_lint.py:54 - scan every line of `check_job(...)`, not `lint_lines(...)`, with the `scripts/\S*\.sh` regex, and first assert the scanned job is non-empty and contains `migrations/*.sh`. Production change it must fail on: adding a `check` job step `run: bash scripts/drive-loop.sh --help` to `.github/workflows/ci.yml`. The match count goes from 0 before that change to 1 after it. Record a claim row for "no command in the check job" with that break.
- [ ] ENG-308-implementer-5.md Mutation checks - add claim rows for `tests/acceptance/test_ci_lint.py:90` "a glob with no file is reported" (break: `unmatched` returns `[]`, fails at :93) and `tests/acceptance/test_ci_lint.py:97` "only the check job is read" (break: `check_job` never stops at the next job, fails at :99), in the next implementer report.

## Rework 2 - 2026-12-23 (review)
Source: reports/ENG-308-review-8.md; passed tips: none; bounced tip: 35e445857e64adb43d4eb71e29bac7cc803349fb

### Required fixes
- [ ] tests/acceptance/test_ci_lint.py:86 - take the globs from every line of `check_job(...)` (after asserting it is not None), not from `load()`/`lint_lines`, keeping the two `assertIn` lines and `assertEqual(unmatched(globs), [])`. Production change it must fail on: add a `check` job step `run: ls nothing-here/*.py` to `.github/workflows/ci.yml`. `unmatched(globs)` goes from `[]` before that change to `['nothing-here/*.py']` after it. Record a claim row `claim tests/acceptance/test_ci_lint.py:86 every glob in the job matches a file` with that break.

## Rework 3 - 2026-12-23 (review)
Source: reports/ENG-308-review-10.md; passed tips: none; bounced tip: 19db62a92590ad499b1f51c1973b88a789486291

### Required fixes
- [ ] tests/acceptance/test_ci_lint.py:43 - add a helper `read_check_job()` that opens `WORKFLOW`, calls `check_job`, asserts the result is not None ("ci.yml has no check job"), and returns the job lines. Make `load()` return `lint_lines(read_check_job())`. Have `test_no_command_names_a_scripts_sh_path` (:52-54), `test_migration_check_runs_once_in_the_job` (:80-81) and `test_every_glob_in_the_job_matches_a_file` (:87-89) call it instead of repeating the `open`/`check_job`/`assertIsNotNone` setup. Keep every later assertion unchanged, and re-record the Mutation checks rows for the shifted lines.
