# ENG-308 review 10

Branch eng-308-ci-lint-python, tip 19db62a92590ad499b1f51c1973b88a789486291, base origin/main (6fc2736e). This re-reviews the rework after review 8 bounced 35e44585. I ran the full review.

## Review 8 fix

- test_ci_lint.py:86: landed. `test_every_glob_in_the_job_matches_a_file` now reads `check_job(...)` and asserts it is not None (:89). It takes `path_globs(job)` over every line of the job, and it keeps both `assertIn` lines and `assertEqual(unmatched(globs), [])`.
  - I reproduced it in the scratch by adding the step `- name: List` / `run: ls nothing-here/*.py` to the `check` job. The test failed at :93 with `['nothing-here/*.py'] != []`.
  - I reset the file afterwards, and `git diff --exit-code` was clean.
- Report 9 has the claim row `claim tests/acceptance/test_ci_lint.py:86 every glob in the job matches a file`, failing at :93.

## Blocking findings

1. tests/acceptance/test_ci_lint.py:52-54, :80-81, :87-89 - convention - Three tests repeat the same setup instead of using a helper (common.md Tests: setup shared by three or more tests goes in a helper).
   - `test_no_command_names_a_scripts_sh_path`, `test_migration_check_runs_once_in_the_job` and `test_every_glob_in_the_job_matches_a_file` each repeat `with open(WORKFLOW) as f: job = check_job(f.read())`. Two of them also repeat `self.assertIsNotNone(job, "ci.yml has no check job")`.
   - `load()` (:43-47) already does exactly that read and assert, but it returns only `lint_lines(job)`.
   - The repeat also leaves `test_migration_check_runs_once_in_the_job` without the None guard: on a renamed job it raises `TypeError` from `"\n".join(None)` instead of the "no check job" message.
   - Direction: split `load()` in two.
     - A new helper `read_check_job()` opens `WORKFLOW`, calls `check_job`, asserts the result is not None with "ci.yml has no check job", and returns the job lines.
     - `load()` becomes `return lint_lines(read_check_job())`.
     - The three tests call `read_check_job()` and drop their own `open`, `check_job` and `assertIsNotNone` lines. `test_migration_check_runs_once_in_the_job` joins `read_check_job()`.
     - Keep every assertion that follows the setup unchanged.
   - Re-record the Mutation checks rows for the lines that shift, in the next implementer report. The `check:` -> `lint:` rename break now fails inside `read_check_job()`, called from each of the three tests.

## Acceptance criteria

1. No `scripts/*.sh` path in the check job, and `bash -n` plus `shellcheck -S warning` run over `migrations/*.sh`: **pass**.
   - `ci.yml:25-26` run both over `migrations/*.sh` only, and no command in the job names a `scripts/` `.sh` path.
   - Test :51-56 scans the whole job, and its break (a `bash scripts/drive-loop.sh --help` step) is recorded failing at :56.
2. `py_compile` covers bot, scripts, tests/acceptance and migrations; the prompt tests run through `unittest discover -s tests/acceptance -p`; `migration-check.py` runs exactly once: **pass**.
   - Evidence: `ci.yml:24`, `:27-28` and `:32`.
   - Tests :66, :72 and :79 each have item and per-claim rows. Every claim row's break removes only that one command, or narrows only that one target.
3. Every path glob in the job matches a file: **pass**.
   - All six globs match: `bot/*.py`, `integrations/*/*.py`, `migrations/*.py` (020-python-allow-rules.py), `migrations/*.sh` (12 tracked files), `scripts/*.py` and `tests/acceptance/*.py`.
   - Test :86 now reads every job line, and I reproduced its failure.
4. CLAUDE.md bullet: **pass**.
   - It names `py_compile` for a changed Python script, and `bash -n` plus `shellcheck -S warning` only for `migrations/*.sh`.
   - It says "CI runs these checks", and it keeps the `$TMPDIR` scratch run and the `commands.acceptance` sentence.
5. `commands.lint`, test_ci_shard, load-budget and allow-coverage pass, and no existing test changes an assertion: **pass**.
   - I ran the On-merge `commands.lint` in the scratch: green, LINT-OK. The allow-coverage run was 20 OK and the load-budget run 8 OK. `shellcheck` is installed.
   - `test_ci_*.py` ran 137 OK, `test_migration_check.py` 17 OK, and `test_ci_lint.py` 8 OK.
   - The diff adds one test file and edits no pre-existing test.
6. No INVARIANTS.md regressions: **pass**.

## Invariants touched

- Rules agree across agents: holds. I grepped agents/, commands/, pipelines/, references/, docs/, README.md, templates/, hooks/ and .github/ for `shellcheck`, `bash -n`, `py_compile` and `scripts/*.sh`. The only hits are ci.yml and the CLAUDE.md bullet. The REPO.md "CI behavior" note (lint runs `bash -n`, `py_compile` and `shellcheck -S warning`) stays true.
- State upgrades are never skipped: holds. No template, migration or state format changes.
- No owner answer is lost: holds. `bot/*.py` is still compiled.
- Merging stays gated: holds; there is no new gh call.
- Plugin paths stay portable: not affected.

## Spec checklist and scope

- Contracts, Scope and Naming: clean.
- The engine-invariant items do not apply: the diff touches no agents/, commands/, pipelines/, references/, templates/, migrations/, bot/ or scripts/ path.
- The diff matches design M7.4: the glob guard and `py_compile` only, with no third-party linter.
- The REPO.md `commands.lint` edit is left to On merge.
- No invented constants.

## Mutation-items check

- I ran `mutation-items.py check <task checkout> origin/main` over ENG-308-implementer-5.md, -7.md and -9.md. It printed nothing and exited 0, so the hash is current.
- No acceptance-test report exists, so I passed no `--skip-hash` and no `--skip-item`.
- I read every claim row; each failing line is the assertion that checks the claim.
- After finding 1, the shifted lines need fresh rows.

## Bot reconciliation

REPO.md has no `reviewBot` block, so I skipped the bot section.

## Non-blocking notes

- `check_job` (:12-23) is close to `block()` in `test_ci_shard.py:45-56`. It matches a nested job header rather than a column-0 key, so the copy is defensible.
- CLAUDE.md names `bot/` and `tests/` as `py_compile` targets that "CI runs". CI compiles only `bot/*.py` and `tests/acceptance/*.py`. The wording is the ticket's own (also noted in reviews 6 and 8).
- Report 7's claim rows at :92 and :99 point at lines that moved. Report 9 re-records them at :95 and :102.

## Coverage

- Reviewed `.github/workflows/ci.yml`, `CLAUDE.md` and `tests/acceptance/test_ci_lint.py`, against `test_ci_shard.py`.
- Rule sources applied: LESSONS.md (the `tests/acceptance/**` entry, which does not apply because the test uses no git), spec-checklist.md, INVARIANTS.md and design M7.4.
- No UI is involved and `commands.preview` is empty, so no UI inspection ran. The LSP tool was not used.
- REPO.md Review checklist: I checked the Every diff steps. The Scripts, Bot, Hook and Engine prompts sections do not apply to these paths.

## Required fixes

- [ ] tests/acceptance/test_ci_lint.py:43 - add a helper `read_check_job()` that opens `WORKFLOW`, calls `check_job`, asserts the result is not None ("ci.yml has no check job"), and returns the job lines. Make `load()` return `lint_lines(read_check_job())`. Have `test_no_command_names_a_scripts_sh_path` (:52-54), `test_migration_check_runs_once_in_the_job` (:80-81) and `test_every_glob_in_the_job_matches_a_file` (:87-89) call it instead of repeating the `open`/`check_job`/`assertIsNotNone` setup. Keep every later assertion unchanged, and re-record the Mutation checks rows for the shifted lines.

## Verdict
verdict: REQUEST_CHANGES
tip: 19db62a92590ad499b1f51c1973b88a789486291
text-only: no
