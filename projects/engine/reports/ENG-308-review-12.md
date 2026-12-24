# ENG-308 review 12

Branch eng-308-ci-lint-python, tip fa88391e24ad184d22dcd7318393008f8bf8dd91, base origin/main (6fc2736e, unchanged since review 10). This re-reviews the rework after review 10 bounced 19db62a9. I ran the full review. The delta since 19db62a9 touches only tests/acceptance/test_ci_lint.py.

## Review 10 fix

- test_ci_lint.py:43 landed as dictated.
  - `read_check_job()` (:43-47) opens `WORKFLOW`, calls `check_job`, asserts not None with "ci.yml has no check job", and returns the job lines.
  - `load()` (:50-51) is `return lint_lines(read_check_job())`.
  - `test_no_command_names_a_scripts_sh_path` (:56), `test_migration_check_runs_once_in_the_job` (:82) and `test_every_glob_in_the_job_matches_a_file` (:88) call it. Every later assertion is byte-identical to 19db62a9.
  - `test_migration_check_runs_once_in_the_job` now gets the None guard.
- Reproduced in the scratch: I renamed the `check:` job to `lint:` in ci.yml. Six tests failed at :46 inside `read_check_job` (the two pure-parser tests correctly passed). I reset the file and `git diff --exit-code` was clean.
- Report 11 re-records every item and claim row at the shifted lines.

## Blocking findings

None.

## Acceptance criteria

1. No `scripts/*.sh` path in the check job, and `bash -n` plus `shellcheck -S warning` run over `migrations/*.sh`: **pass**. `ci.yml:25-26`. Test :55-58 scans the whole job; its claim row fails at :58.
2. `py_compile` covers bot, scripts, tests/acceptance and migrations; the prompt tests run through `unittest discover -s tests/acceptance -p`; `migration-check.py` runs exactly once: **pass**. `ci.yml:24`, `:27-28`, `:32`. Tests :68, :74 and :81 each have per-row breaks that remove only that one command.
3. Every path glob in the job matches a file: **pass**. Test :87 reads every job line, and its break (`ls nothing-here/*.py`) is recorded failing at :91.
4. CLAUDE.md bullet: **pass**. It names `py_compile` for Python scripts and `bash -n` plus `shellcheck -S warning` only for `migrations/*.sh`. It says "CI runs these checks", and it keeps the `$TMPDIR` and `commands.acceptance` sentences.
5. `commands.lint`, test_ci_shard, load-budget and allow-coverage pass, and no existing test changes an assertion: **pass**.
   - The On-merge `commands.lint` printed LINT-OK in the scratch (allow-coverage 20 OK, load-budget 8 OK, shellcheck present).
   - `test_ci_*.py` ran 137 OK and `test_migration_check.py` 17 OK.
   - No pre-existing test is edited.
6. No INVARIANTS.md regressions: **pass**.

## Invariants touched

- Rules agree across agents: holds. A grep of agents/, commands/, pipelines/, references/, docs/, README.md, templates/, hooks/ and .github/ for `shellcheck`, `bash -n` and `scripts/*.sh` finds only ci.yml.
- State upgrades are never skipped: holds. No migration or state format changes.
- No owner answer is lost: holds. `bot/*.py` is still compiled.
- Merging stays gated: holds.
- Plugin paths stay portable: not affected.

## Mutation-items check

- `mutation-items.py check` ran over the task checkout against origin/main, with implementer reports 5, 7, 9 and 11. It printed nothing and exited 0, so the hash is current.
- No acceptance-test report exists, so I passed no skips.
- I read the claim rows (:55, :87, :93, :100). Each failing line is the assertion that checks its claim.

## Bot reconciliation

REPO.md has no `reviewBot` block, so I skipped this section.

## Non-blocking notes

- `read_check_job` uses a bare `assert`, as `load()` did before. That is consistent within the file.
- The CLAUDE.md note carried over from reviews 6-10 still stands: the bullet says `bot/` and `tests/` while CI compiles `bot/*.py` and `tests/acceptance/*.py`. The wording comes from the ticket.

## Coverage

- Reviewed `.github/workflows/ci.yml`, `CLAUDE.md` and `tests/acceptance/test_ci_lint.py` at the tip, plus the delta since 19db62a9.
- There is no UI and `commands.preview` is empty, so no UI inspection ran. The LSP tool was not used.
- REPO.md Review checklist: I applied the Every diff steps. The Scripts, Bot, Hook and Engine prompts sections do not apply to these paths.

## Verdict
verdict: APPROVE
tip: fa88391e24ad184d22dcd7318393008f8bf8dd91
