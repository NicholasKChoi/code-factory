# ENG-308 review 6

Branch eng-308-ci-lint-python, tip 604a2b97f9615405e053cfaf5161f5d0d4c0ba82, base origin/main (6fc2736e). Full review (first review of this ticket).

## Blocking findings

1. tests/acceptance/test_ci_lint.py:51-54 - test - `test_no_command_names_a_scripts_sh_path` claims, as criterion 1 does, that no command in the `check` job names a `scripts/` `.sh` path. It only scans `lint_lines(job)`, which keeps only lines that hold one of `LINT_WORDS`. Reproduced: I added a step `- name: Drive loop smoke` / `run: bash scripts/drive-loop.sh --help` to the `check` job in my scratch, and all 8 tests passed. The test therefore cannot fail on a whole class of commands the criterion forbids. Direction: run the line-54 regex over every line of `check_job(...)`, not over `lint_lines`. First assert that the job has lines and that the scanned text holds `migrations/*.sh`, so an empty job cannot pass the test. Production change it must fail on: in `.github/workflows/ci.yml`, add `run: bash scripts/drive-loop.sh --help` as a step of the `check` job. Before that change the scan finds 0 matches and the test passes; after it the scan finds 1 match and the test fails. Add a claim row for "no command in the check job" recording that break.
2. ENG-308-implementer-5.md Mutation checks - test - three name claims have no claim row:
   - `test_no_command_names_a_scripts_sh_path` (:51): "no command (of the whole job) names a scripts .sh path". See finding 1.
   - `test_a_glob_with_no_file_is_reported` (:90): "a glob that matches no file is reported".
   - `test_only_the_check_job_is_read` (:97): "only the check job is read; a later job's lines are not".

   The item rows for these tests exist, but the rule needs one claim row per claim. Direction: add the claim rows. `claim tests/acceptance/test_ci_lint.py:90 a glob with no file is reported` fails at :93 when `unmatched` returns `[]`. `claim tests/acceptance/test_ci_lint.py:97 only the check job is read` fails at :99 when `check_job` never stops at the next job. Re-run both breaks and record them.

## Acceptance criteria

1. No `scripts/*.sh` in the check job; `bash -n` and `shellcheck -S warning` run over `migrations/*.sh`: **fail**. `ci.yml` itself is correct: lines 25-26 run over `migrations/*.sh` only, and the job has no `scripts/*.sh`. The named test cannot fail on a non-lint command that names a `scripts/` `.sh` path (finding 1).
2. `py_compile` runs over bot, scripts, tests/acceptance and migrations; the two prompt tests run through `unittest discover -s tests/acceptance -p`; `migration-check.py` runs once: **pass**. `ci.yml:24`, `:27-28` and `:32`. Tests :64, :70 and :77 have mutation rows. `migration-check.py` stays in the "Migration numbers" step.
3. Every glob matches a file: **pass**. The globs are `bot/*.py`, `scripts/*.py`, `tests/acceptance/*.py`, `migrations/*.py` (020-python-allow-rules.py), `integrations/*/*.py` and `migrations/*.sh` (12 files). Each one matches a file, and test :84 checks this.
4. CLAUDE.md bullet: **pass**. It names `py_compile` for changed Python scripts, and `bash -n` plus `shellcheck -S warning` only for `migrations/*.sh`. It says "CI runs these checks", and it keeps the `$TMPDIR` scratch run and the `commands.acceptance` sentence.
5. `commands.lint`, test_ci_shard, load-budget and allow-coverage pass, and no existing test assertion changed: **pass**. I ran the current `commands.lint` with `migrations/*.py` added: green. `test_ci_*.py` ran 137 OK and `test_migration_check.py` ran 17 OK. The diff edits no pre-existing test.
6. No INVARIANTS.md regressions: **pass** (see below).

## Invariants touched

- Rules agree across agents: holds. Only generic mentions of `commands.lint` exist under agents/ and commands/, and nothing outside `ci.yml` and CLAUDE.md names the lint commands.
- State upgrades are never skipped: holds. No migration, template or state format changes.
- Merging stays gated: holds. No new `gh pr` calls.
- No owner answer is lost, and Plugin paths stay portable: not affected.

## Spec checklist

Contracts, Scope and Naming are clean. Only `ci.yml`, CLAUDE.md and the new test changed, and nothing is out of scope. No open questions, so no invented constants. The REPO.md `commands.lint` edit is correctly left to On merge.

## Mutation-items check

`mutation-items.py check <task checkout> origin/main ENG-308-implementer-5.md` printed nothing (exit 0), so every item row is present and the hash is current. Claim rows were checked by reading (finding 2).

## Bot reconciliation

REPO.md has no `reviewBot` block, so the bot section was skipped.

## Non-blocking notes

- CLAUDE.md lists `bot/` and `tests/` as `py_compile` targets that "CI runs". CI compiles `bot/*.py` and `tests/acceptance/*.py` only. `bot/tests/*.py` is exercised by the unit step importing it instead, so the statement holds in effect. The wording is the ticket's own.
- `check_job` repeats the shape of `block` in `tests/acceptance/test_ci_shard.py:45-56` and does not import it. Importing across test modules is not done in this repo, so this is fine.
- `integrations/*/*.py` stays in the `py_compile` line. It was already there at the base, and the ticket says to keep existing lines.

## Coverage

I reviewed `.github/workflows/ci.yml`, `CLAUDE.md` and `tests/acceptance/test_ci_lint.py`, against `test_ci_shard.py`, `test_migration_check.py:164-171` and `test_modelcheck.py:214-221`. No UI is involved and `commands.preview` is empty, so no UI inspection ran. The LSP tool was not used (no symbol callers apply). REPO.md has review checklist sections for Every diff and Scripts. Scripts does not apply (no `scripts/` change), and the Every diff items were checked.

## Required fixes

- [ ] tests/acceptance/test_ci_lint.py:54 - scan every line of `check_job(...)`, not `lint_lines(...)`, with the `scripts/\S*\.sh` regex, and first assert the scanned job is non-empty and contains `migrations/*.sh`. Production change it must fail on: adding a `check` job step `run: bash scripts/drive-loop.sh --help` to `.github/workflows/ci.yml`. The match count goes from 0 before that change to 1 after it. Record a claim row for "no command in the check job" with that break.
- [ ] ENG-308-implementer-5.md Mutation checks - add claim rows for `tests/acceptance/test_ci_lint.py:90` "a glob with no file is reported" (break: `unmatched` returns `[]`, fails at :93) and `tests/acceptance/test_ci_lint.py:97` "only the check job is read" (break: `check_job` never stops at the next job, fails at :99), in the next implementer report.

## Verdict
verdict: REQUEST_CHANGES
tip: 604a2b97f9615405e053cfaf5161f5d0d4c0ba82
text-only: no
