# ENG-308 review 8

Branch eng-308-ci-lint-python, tip 35e445857e64adb43d4eb71e29bac7cc803349fb, base origin/main (6fc2736e). Rework re-review of the tip bounced in review 6 (604a2b97), run in full.

## Review 6 fixes

- test_ci_lint.py:54: landed. `test_no_command_names_a_scripts_sh_path` (:51-56) now scans every line of `check_job(...)`. It first asserts the job is not None (:54) and that it contains `migrations/*.sh` (:55). Reproduced: I added a `check` step `run: bash scripts/drive-loop.sh --help`, and the test failed at :56. I reset the file afterwards and `git diff --exit-code` was clean.
- Claim rows: landed. Report 7 has `claim :92 a glob with no file is reported` (fails at :95), `claim :99 only the check job is read` (fails at :101), and `claim :51 no command in the check job ...` (fails at :56).

## Blocking findings

1. tests/acceptance/test_ci_lint.py:86-90 - test - The test `test_every_glob_in_the_job_matches_a_file` claims that every glob in the job matches a file, and criterion 3 adds "so no command in the job receives an unmatched literal". The test takes its globs from `load()`, which returns only `lint_lines(job)`, the lines that hold one of `LINT_WORDS`. So a glob in any other `check` command is never checked. This is the same gap as review 6 finding 1, in a different test.
   - Reproduced at this tip. I added the step `- name: List` / `run: ls nothing-here/*.py` to the `check` job.
   - `unmatched(path_globs(lint_lines(job)))` returned `[]`, so the test passes. `unmatched(path_globs(job))` returned `['nothing-here/*.py']`.
   - Over the unmodified job, `path_globs(job)` gives the same six globs the lint lines give (`bot/*.py`, `integrations/*/*.py`, `migrations/*.py`, `migrations/*.sh`, `scripts/*.py`, `tests/acceptance/*.py`). Scanning the whole job therefore adds no false glob today.
   - Direction: in this test, read the job with `check_job(...)` and assert it is not None. Then take `globs = path_globs(job)` over every job line instead of `load()`, keeping the two `assertIn` lines and the `unmatched(globs) == []` assertion.
   - Production change it must fail on: add the step `run: ls nothing-here/*.py` to the `check` job in `.github/workflows/ci.yml`. Before that change `unmatched(globs)` is `[]`; after it, `['nothing-here/*.py']`.
   - Record a claim row `claim tests/acceptance/test_ci_lint.py:86 every glob in the job matches a file` with that break.

## Acceptance criteria

1. No `scripts/*.sh` path in the check job, and `bash -n` plus `shellcheck -S warning` run over `migrations/*.sh`: **pass**. `ci.yml:25-26` run over `migrations/*.sh` only. The job names no `scripts/` `.sh` path. Test :51-56 scans the whole job, and I reproduced its failure.
2. `py_compile` covers bot, scripts, tests/acceptance and migrations; the prompt tests run through `unittest discover -s tests/acceptance -p`; `migration-check.py` runs exactly once: **pass**. Evidence is `ci.yml:24`, `:27-28` and `:32`. Tests :66, :72 and :79 have item and claim rows.
3. Every path glob in the job's lint commands matches a file: **fail**. `ci.yml` itself is correct: all six globs match (`migrations/*.py` matches 020-python-allow-rules.py, and `migrations/*.sh` matches 12 files). But the named test misses a glob in any non-lint command of the job, which the criterion's "no command in the job" covers (finding 1).
4. CLAUDE.md bullet: **pass**. It names `py_compile` for a changed Python script, and `bash -n` plus `shellcheck -S warning` only for `migrations/*.sh`. It says "CI runs these checks", and it keeps the `$TMPDIR` scratch run and the `commands.acceptance` sentence.
5. `commands.lint`, test_ci_shard, load-budget and allow-coverage pass, and no existing test changes an assertion: **pass**.
   - I ran `commands.lint` with `migrations/*.py` added, in the scratch: green, and shellcheck is installed (`/usr/bin/shellcheck`).
   - `test_ci_*.py` ran 137 OK, `test_migration_check.py` 17 OK, and `test_ci_lint.py` 8 OK.
   - The diff edits no pre-existing test.
6. No INVARIANTS.md regressions: **pass**.

## Invariants touched

- Rules agree across agents: holds. A grep for `shellcheck`, `bash -n` and `py_compile` across agents/, commands/, pipelines/, references/, docs/, README.md and templates/ finds no other statement of the lint commands.
- State upgrades are never skipped: holds. No migration, template or state format changes.
- No owner answer is lost: holds. `bot/*.py` is still compiled.
- Merging stays gated: holds. Plugin paths stay portable: not affected.

## Spec checklist and scope

- Contracts, Scope and Naming: clean.
- Only `ci.yml`, CLAUDE.md and the new test changed. The REPO.md `commands.lint` edit is correctly left to On merge.
- Nothing out of scope is implemented, and no constant was invented.

## Mutation-items check

I ran `mutation-items.py check <task checkout> origin/main ENG-308-implementer-5.md ENG-308-implementer-7.md`: it printed nothing, exit 0, and the hash `113ca24af75dbdcf` is current at 35e44585. I checked the claim rows by reading. Each name claim has a row whose failing line checks it, except the gap in finding 1: the `:86` claim row's break is limited to lint-line globs.

## Bot reconciliation

REPO.md has no `reviewBot` block, so the bot section was skipped.

## Non-blocking notes

- Report 7 has an item row for `tests/acceptance/test_ci_lint.py:53`, which is not an item line; `LINT_WORDS` is line 9. The row is harmless.
- CLAUDE.md lists `bot/` and `tests/` as `py_compile` targets that "CI runs". CI compiles `bot/*.py` and `tests/acceptance/*.py`; `bot/tests/*.py` is compiled in effect by the unit step importing it. The wording is the ticket's own (also noted in review 6).
- `integrations/*/*.py` stays in the `py_compile` line, as it was at the base.

## Coverage

- Reviewed `.github/workflows/ci.yml`, `CLAUDE.md` and `tests/acceptance/test_ci_lint.py`, against `test_ci_shard.py`.
- Rule sources applied: LESSONS.md (the `tests/acceptance/**` git-version entry; no git use in the test), spec-checklist.md and INVARIANTS.md.
- No UI is involved and `commands.preview` is empty, so no UI inspection ran. The LSP tool was not used.
- REPO.md Review checklist: Every diff was checked. Scripts does not apply, since the diff changes nothing under `scripts/` or `migrations/`.

## Required fixes

- [ ] tests/acceptance/test_ci_lint.py:86 - take the globs from every line of `check_job(...)` (after asserting it is not None), not from `load()`/`lint_lines`, keeping the two `assertIn` lines and `assertEqual(unmatched(globs), [])`. Production change it must fail on: add a `check` job step `run: ls nothing-here/*.py` to `.github/workflows/ci.yml`. `unmatched(globs)` goes from `[]` before that change to `['nothing-here/*.py']` after it. Record a claim row `claim tests/acceptance/test_ci_lint.py:86 every glob in the job matches a file` with that break.

## Verdict
verdict: REQUEST_CHANGES
tip: 35e445857e64adb43d4eb71e29bac7cc803349fb
text-only: no
