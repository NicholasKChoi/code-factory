# ENG-297 review 6

Branch `eng-297-port-migration-check`, tip `3df8060f6c5ccde61c228250d4f94013814f31c0`, base `origin/main` f04bd5d. This is a re-review after Rework 1, which review 4 bounced at `5fbec3e`. The rework was not text-only, so this is not delta mode. The whole branch diff was read again. The delta since `5fbec3e` is one added test, `test_migration_check.py:156-161`, and I checked it in full against each Required fix. Scratch: `review-eng-297-port-migration-check`, now removed.

## Blocking findings

None.

## Rework 1 Required fixes

1. `:154` new case - **landed**. `test_a_020_sh_fails_below_a_021_py_and_019_sh_is_not_named` (`:156`) builds the tree `numbered(18, ["019-a.sh", "020-x.sh", "021-y.py"])`. It asserts exactly one line (`:159`), and that the line contains `020-x.sh` (`:160`) and `.py or .md` (`:161`).
   - Reading `migration-check.py:38-39`: only `020-x.sh` matches `.sh` and `n > 19`. The highest number is 21, which matches stateVersion 21, and there are no gaps, so the output is exactly one line.
   - Under the highest-only break, `files[21]` is a `.py`, so the run exits 0 and the test fails at `:39`.
   - Under the `highest > LAST_SH` break, `019-a.sh` is flagged too, so there are 2 lines and the test fails at `:159`.
   - Both breaks are recorded as item and claim rows in `ENG-297-implementer-5.md`.
2. Claim rows for `:126` ("019 sh passes as the boundary", "is not read as octal") - **landed**, with the breaks and failing lines as directed.
3. Claim rows for `:131` ("021 sh fails", "beside a passing 020 py") - **landed**, with the breaks and failing lines as directed.
4. Model `consistent` row break - **landed**. The break flags every `.sh`. `test_py_consistent` then fails on the exit code (`modelcheck.py:371`, checked before stdout). The `consistent` state holds `001-a.sh` and `003-c.sh`, so the break has to change that row's result, and the exit is part of the row. That is a valid failing check for the row.

## Acceptance criteria

1. Model loads, both impls, exits 0/1 used, shared tree, no `.sh` above 019 row, `.sh` absent with a test - **pass**.
   - `origin.commit` is f04bd5d, the PR base.
   - The states are unchanged since review 4, where all 9 `sh` rows passed against the archive.
   - `test_migration_check.py:166` and `test_migration_check_model.py:124` fail if the `.sh` exists.
2. Behavior kept - **pass**. `scripts/migration-check.py` is unchanged since review 4. That review compared it line by line with the deleted `.sh`: glob, base 10, dangling-symlink skip, messages byte for byte, and the `stateVersion` line read. Every pre-existing `NumberingTest` assertion is unchanged.
3. New rule (rework 1) - **pass**.
   - `:111`: 020 `.sh` fails, 020 `.py` and `.md` pass.
   - `:126`: the 019 boundary, and 019 is not read as octal.
   - `:131`: 021 `.sh` fails beside a 020 `.py`.
   - `:156`: in a tree with `019-a.sh`, `020-x.sh`, `021-y.py`, the one line names `020-x.sh`. This catches the highest-only reading.
   - `:137`: `100-x.sh` fails.
   - Each of the string compare, `>=019`, `>020`, and highest-only alternatives has a recorded failing break.
4. Reported with the others - **pass** (`:142`, `:149`).
5. CI step test - **pass** (`:165-171`). `ci.yml:28` runs `python3 scripts/migration-check.py`.
6. `upgrade.md` "Writing a migration" - **pass**.
   - A new migration is `.py` or `.md`.
   - Existing `.sh` migrations (up to 019) stay as they are.
   - CI fails a `.sh` numbered above 019.
   - The CI sentence names `scripts/migration-check.py`, and each cause it lists is true of `check()`.
   - No file under `commands/`, `agents/`, `pipelines/`, `references/`, `docs/`, `.github/`, or `README.md` names `migration-check.sh`.
   - `test_allow_coverage.py` (20 OK) and `test_load_budget.py` (8 OK) pass.
7. Every test that ran the `.sh` now runs the `.py` - **pass**. No test-file change since review 4 other than the added case.
8. `commands.lint` and the full suite - lint **pass** within the ticket's allowance; full suite **unverified**.
   - These lint stages passed in the review scratch: `bash -n`, `py_compile`, `shellcheck -S warning` (silent), and the two prompt tests.
   - `python3 scripts/migration-check.py` printed nothing and exited 0.
   - The last lint stage, `bash scripts/migration-check.sh`, exits 127 because the file is deleted. That is expected until the On merge edit lands.
   - The full acceptance suite is acceptance-test's to run.
9. No INVARIANTS.md regressions - **pass**.

## Invariants touched

- State upgrades are never skipped - holds. No `migrations/` or `templates/` change, and the script still enforces numbering and `stateVersion`.
- Rules agree across agents - holds. `upgrade.md` is the only prompt naming the script, and it agrees with the step 2 `.sh` dispatch it keeps.
- Plugin paths stay portable - holds.
- Merging stays gated - holds. The script calls no `gh`.
- No owner answer is lost - not touched.

## Mutation record

- I ran `mutation-items.sh check worktrees/eng-297-port-migration-check origin/main ENG-297-implementer-3.md ENG-297-implementer-5.md`. It exited 0 and printed no item lines. It skipped `models/migration-check.json` as an unrecognized kind, so I checked the model rows by reading. No acceptance-test report exists, so no `--skip-hash` or `--skip-item` was used.
- I checked the claim rows for `:156` by reading. "020 sh fails below a 021 py" maps to the highest-only break, failing at `:39` through `:158`. "019 sh is not named" maps to the also-flag-019 break, failing at `:159`.
- The CallerTest rows follow the 7-line shift, now `:165-171`.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Conventions

- The new test reuses the `tree`, `numbered`, and `fails` helpers and matches the shape of its siblings at `:131-135`.
- The new case does not reach the table threshold. It is one case, and its setup is the shared helper.
- The commit message holds no ticket id or process history.

## Non-blocking notes

- The `:160` and `:161` rows say "not rerun; same shape as :115/:116". Reading the code, dropping the file name or the ".py or .md" text from `migration-check.py:39` fails those assertions. I see no gap.
- No test pins that a dangling symlink in `migrations/` is skipped. The base behavior is kept, and this was already noted in review 4.
- REPO.md `commands.lint` still runs `bash scripts/migration-check.sh`. The manager must apply the On merge edit at merge, or lint fails on every branch.

## Coverage

- Files reviewed:
  - the full branch diff: `scripts/migration-check.py`, the deleted `scripts/migration-check.sh`, `.github/workflows/ci.yml`, `commands/upgrade.md`, `tests/acceptance/models/migration-check.json`, `tests/acceptance/test_migration_check_model.py`, `tests/acceptance/test_migration_check.py`;
  - the delta `5fbec3e..3df8060` in full;
  - `tests/acceptance/modelcheck.py:360-380`, for the order in which the row checks run.
- No UI in the diff, so no inspection.
- REPO.md Review checklist: I applied the "Every diff" and "Scripts" sections. The diff changes no REPO.md field and no state format, has no destructive step, and the script runs no git command.
- I ran no acceptance tests and no mutations.

## Verdict
verdict: APPROVE
tip: 3df8060f6c5ccde61c228250d4f94013814f31c0
