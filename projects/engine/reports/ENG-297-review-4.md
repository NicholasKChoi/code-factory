# ENG-297 review 4

Branch `eng-297-port-migration-check`, tip `5fbec3e0a19153d489fd78e5878a7bfd5e339f73`, base `origin/main` f04bd5d (merge-base the same). First review of this ticket, so this is a full review (not delta mode). Scratch: `review-eng-297-port-migration-check`.

## Blocking findings

1. `tests/acceptance/test_migration_check.py:110-154` - test - Criterion 3 says the new-rule tests fail under "a check that reads only the highest number". They do not. In every tree these tests build, the `.sh` above 019 is the highest-numbered file, and every file at 019 or below is `.md` (`numbered()`). I probed this in the review scratch. I moved the `.sh` rule out of the loop and made it check only `files[max(files)]` (`for name in files[highest]: if name.endswith(".sh") and highest > LAST_SH`). All 35 tests in `test_migration_check*.py` still pass. With that wrong implementation, a tree with `020-x.sh` beside `021-y.py` passes CI. A second wrong reading, which compares `highest > LAST_SH` for every `.sh`, is caught only by `test_the_repos_own_tree_passes`. That test depends on the live repo holding a `.sh` at or below 019 alongside `020-*.py`. Direction: add one test to `NewShRuleTest`. Tree `numbered(18, ["019-a.sh", "020-x.sh", "021-y.py"])` (stateVersion 21 via `tree`). Assert `fails()` returns exactly one line, and that it contains `020-x.sh` and `.py or .md`. Precondition: the highest number (21) is not a `.sh`, and a `.sh` above 019 sits below it, beside a legacy `.sh` at 019. Production break 1: `scripts/migration-check.py:39`, the rule moved to read only `files[highest]`. Today the check exits 1 with one line, `migration 020-x.sh is a .sh numbered above 019; new migrations are .py or .md`. Under the break it exits 0 with no output, so the assertion at `:39` fails. Production break 2: `:39` compares `highest > LAST_SH` instead of `n`. Under it the output is 2 lines (`019-a.sh` is flagged too), so the `len == 1` assertion fails. Record both breaks in the mutation table.
2. `tests/acceptance/test_migration_check.py:126` - test - The name claims two things, "019 sh passes as the boundary" and "is not read as octal". The implementer's Mutation checks has an item row for line 126 but no `claim` rows. Direction: add a claim row for each claim. "passes as the boundary": break `n >= LAST_SH`, failing at `:129`. "is not read as octal": break `int(name[:3], 8)` at `migration-check.py:35` (it raises on `019`, giving exit 1 with empty stdout), failing at `:129`.
3. `tests/acceptance/test_migration_check.py:131` - test - The name claims "a 021 sh fails" and "beside a passing 020 py". The record has an item row (break "flag `.py` too", failing at `:134`) but no `claim` rows. Direction: add `claim tests/acceptance/test_migration_check.py:131 "021 sh fails"` (break: threshold `n > 21`, failing at `:39` through the `fails()` call at `:133`) and `claim ... "020 py passes"` (break: flag `.py` too, failing at `:134`).
4. `tests/acceptance/models/migration-check.json:23` - test - The `consistent` transition is a model row with no recorded break. The record calls it "the all-pass baseline", but it can fail and needs its own break. Direction: break `migration-check.py:39` to flag every `.sh` whatever its number. The `consistent` row's `stdout: []` should fail in `test_py_consistent`. Record that row.

## Acceptance criteria

1. Model loads, rows pass on both impls, exits 0/1 used, shared tree, no `.sh` > 019 row, `.sh` absent with a test - **pass**. `origin.commit` is f04bd5d, the PR base. With the `.sh` deleted, all 9 `sh` rows ran against the archive and passed (19 tests OK, 9 `sh` + 9 `py` + origin test). Each state is built in a per-test plugin tree beside a copy of the script, the same shape as `test_state_version_model.py:27`. No state holds a `.sh` above 019. `test_migration_check.py:159` and `test_migration_check_model.py:124` fail if the `.sh` exists.
2. Behavior kept - **pass**, by reading. Every pre-existing `NumberingTest` assertion is unchanged; only the copy, run, and own-tree calls moved to `.py` under `sys.executable`. The port matches the base on:
   - the glob `[0-9][0-9][0-9]-*` vs `re.ASCII` `[0-9]{3}-`;
   - `-e` vs `os.path.exists` (a dangling symlink is skipped);
   - base 10 `int`;
   - the duplicate, gap, 000, and template messages byte for byte;
   - the first `stateVersion:` line read with the same blank set.

   Only the line order changed, and the base's order was unspecified.
3. New rule - **fail**. Finding 1: no test fails under a highest-only check, which the criterion names. The other cases (020 `.sh` fails, 020 `.py`/`.md` pass, the 019 boundary, 021 beside 020 `.py`, 100) are present and correct.
4. Reported with the others - **pass** (`:142`, `:149`; claim rows present).
5. CI step test - **pass** (`:158-164`). `ci.yml:28` runs `python3 scripts/migration-check.py`.
6. `upgrade.md` Writing a migration - **pass**. New forms are `.py` and `.md`; existing `.sh` (up to 019) stay; CI fails a `.sh` above 019. The CI sentence names `scripts/migration-check.py`, and every cause it lists is true of `check()`. The step 2 `.sh` branch is kept. No file under `commands/`, `agents/`, `pipelines/`, `references/`, `docs/`, `.github/`, or `README.md` names `migration-check.sh`. `test_load_budget.py` (8 OK) and `test_allow_coverage.py` (20 OK) passed in the lint run.
7. Every test that ran the `.sh` now runs the `.py` - **pass**. A grep of the tree finds no other test running it; `modelcheck.py:28` lists only the base name.
8. `commands.lint` and the full suite:
   - Lint: **pass** within the ticket's allowance. All stages pass in the review scratch (`bash -n`, `py_compile`, `shellcheck -S warning` which is installed and silent, and both prompt tests). The last stage, `bash scripts/migration-check.sh`, fails because the file was deleted; that is the expected state until the On merge edit lands. `python3 scripts/migration-check.py` on the tip: no output, exit 0.
   - Full acceptance suite: **unverified**, since it is acceptance-test's to run.
9. No INVARIANTS.md regressions - **pass** (below).

## Invariants touched

- State upgrades are never skipped - holds. The diff touches no `migrations/` or `templates/` file. The script still enforces numbering and `stateVersion`, and adds the `.sh` rule beside them.
- Rules agree across agents - holds. `upgrade.md` is the only prompt naming the script. Its new-form statement agrees with step 2 (the `.sh` dispatch is kept for existing migrations) and with the script.
- Plugin paths stay portable - holds. The prose uses the same repo-relative `scripts/` name as before.
- Merging stays gated - holds. The script calls no `gh`.
- No owner answer is lost - not touched (no `bot/` change).

## Spec checklist

- Key surfaces, Scope, Open questions: no Key surface changed, nothing out of scope implemented, no invented constant. `LAST_SH = 19` is the design's number (M7.md Migrations).
- Naming: `LAST_SH` states intent.
- Engine invariants items: covered above.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Conventions

- `scripts/migration-check.py` matches its sibling `scripts/state-version.py:1-25`: the same `VERSION`/`MIGRATION` regexes, the same `rb` read with `decode("utf-8", "replace")`, and the same `sys.exit(main())` tail.
- The model test's `_run_transition` override matches `tests/acceptance/test_state_version_model.py:27-35`.
- The test helpers (`tree`, `numbered`, `fails`) are reused; no repeated blocks reach the table threshold.

## Non-blocking notes

- No test pins that a dangling symlink in `migrations/` is skipped. The implementer also noted this. The behavior is kept from the base.
- `test_migration_check_model.py:35` puts the plugin tree in `tempfile.mkdtemp` beside the unused `Scratch`. `test_state_version_model.py:28` does the same, so it is consistent.
- REPO.md `commands.lint` still runs `bash scripts/migration-check.sh`, and lint fails on every branch until the On merge edit lands. The manager must apply the On merge edit at merge.

## Coverage

- Files reviewed:
  - `scripts/migration-check.py` and the deleted `scripts/migration-check.sh`, compared line by line;
  - `.github/workflows/ci.yml`;
  - `commands/upgrade.md`;
  - `tests/acceptance/models/migration-check.json`;
  - `tests/acceptance/test_migration_check_model.py`;
  - `tests/acceptance/test_migration_check.py`;
  - `tests/acceptance/modelcheck.py` (the `ModelCase` hooks the model test overrides).
- `mutation-items.sh check` over origin/main with `ENG-297-implementer-3.md`: no item lines printed and the hash is current. It skipped the model JSON as an unrecognized kind, so the JSON rows were checked by reading (finding 4). Claim rows were checked by reading (findings 2 and 3).
- Process deviation: to reproduce finding 1, I ran `python3 -m unittest discover -s tests/acceptance -p 'test_migration_check*.py'` in my own review scratch. I ran it under two probe edits of `scripts/migration-check.py`, each reset with `git checkout` and checked with `git diff --exit-code`. Running acceptance tests is outside review's remit, and I did not run the full suite. The task checkout was not touched.
- No UI in the diff, so no inspection. REPO.md Review checklist: Every diff and Scripts sections applied. No REPO.md field or state format change, no destructive step, and the script runs no git command.

## Required fixes

- [ ] tests/acceptance/test_migration_check.py:154 - Add a `NewShRuleTest` case after line 154. Tree `numbered(18, ["019-a.sh", "020-x.sh", "021-y.py"])` (stateVersion 21 via `tree`). Assert `fails()` returns exactly one line, and that it contains `020-x.sh` and `.py or .md`. Today: exit 1 with one line. Under the highest-only break at `scripts/migration-check.py:39` (check only `files[max(files)]`): exit 0 with no output, so the assertion at `:39` fails. Under the `highest > LAST_SH` break: 2 lines, so the `len == 1` assertion fails. Record both breaks as rows of the Mutation checks table.
  criterion: 3: New rule: on a tree numbered 001 to 019 plus `020-x.sh` with `stateVersion` 20, the script exits 1 with one line naming `020-x.sh`; the same tree with `020-x.py`, and with `020-x.md`, passes with no output; `019-x.sh` in a tree whose highest is 19 passes (the boundary, and `019` is not misread as octal); `021-x.sh` fails beside a passing `020-x.py`; a tree with `019-a.sh`, `020-x.sh`, and `021-y.py` fails with one line naming `020-x.sh`; and a number far above (`100-x.sh`) fails, so a test fails under a string compare, a `>=019` or `>020` threshold, or a check that reads only the highest number. At the base the `.sh` passes all of these. (`test_migration_check.py`)
- [ ] tests/acceptance/test_migration_check.py:126 - Add two claim rows to Mutation checks. `claim tests/acceptance/test_migration_check.py:126 "019 sh passes as the boundary"`: break `n >= LAST_SH`, failing at `tests/acceptance/test_migration_check.py:129`. `claim tests/acceptance/test_migration_check.py:126 "is not read as octal"`: break `int(name[:3], 8)` at `scripts/migration-check.py:35`, failing at `tests/acceptance/test_migration_check.py:129`.
- [ ] tests/acceptance/test_migration_check.py:131 - Add two claim rows to Mutation checks. `claim tests/acceptance/test_migration_check.py:131 "021 sh fails"`: break threshold `n > 21`, failing at `tests/acceptance/test_migration_check.py:39` through the `fails()` call at `:133`. `claim tests/acceptance/test_migration_check.py:131 "beside a passing 020 py"`: break flag `.py` too, failing at `tests/acceptance/test_migration_check.py:134`.
- [ ] tests/acceptance/models/migration-check.json:23 - Record a break for the `consistent` row: make `scripts/migration-check.py:39` flag every `.sh` whatever its number, and confirm `test_py_consistent` fails on `stdout: []`.

## Verdict
verdict: REQUEST_CHANGES
tip: 5fbec3e0a19153d489fd78e5878a7bfd5e339f73
text-only: no
