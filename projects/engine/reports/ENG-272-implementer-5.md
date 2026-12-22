# ENG-272 implementer report

- Ticket ENG-272, branch `eng-272-port-state-version`, tip `1598c9663e117fa683581ef12476113df7a2eec9` (3 commits on `origin/main` c4a1099), checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-272-port-state-version`.
- Pre-call record: the checkout did not exist before `checkout.sh task`, so the own-commit check was skipped.

## Files touched

- `scripts/state-version.py` (new): the port; docstring is the old header with `.sh` changed to `.py`.
- `scripts/state-version.sh`: deleted.
- `scripts/upgrade-plan.sh`: call line runs `python3 "$scripts/state-version.py"`; stderr message and header comments name `.py`.
- `scripts/migration-check.sh`: header comment names `.py`.
- `commands/manage.md`, `commands/upgrade.md`, `commands/init.md`: call lines are `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/state-version.py" "$FACTORY_DIR"`; prose names `.py`.
- `references/manage/drive.md`: the failed first call names `.py`.
- `tests/acceptance/models/state-version.json`, `tests/acceptance/test_state_version_model.py` (new): model, `origin.commit` c4a1099df1b306d8d2d0c2dd2762187f0e46f759 (the base tip).
- `tests/acceptance/test_state_version.py`: rewritten for the `.py`.
- `tests/acceptance/test_upgrade_plan.py`, `test_upgrade_auto_migration.py`, `test_task_clones_migration.py`, `test_board_followup_migration.py`, `test_board_links_migration.py`, `test_board_retro_migration.py`, `test_pass_driver_migration.py`, `test_required_checks_migration.py`, `test_python_allow_rules_migration.py`: switched to the `.py`.

## Tests run

- Model written and passing on the live `.sh` first (5 tests; only the "live .sh is gone" test failed, as designed, until the delete). After the port: `test_state_version.py` + `test_state_version_model.py` 13 + 10 pass (`python3 -m unittest discover -s tests/acceptance -p 'test_state_version*.py'`, OK); `test_upgrade_plan.py` OK.
- Full acceptance suite `scripts/test-parallel.sh` at the first commit: 103/103 modules passed. After it only a test file changed (`test_state_version.py`, `test_upgrade_plan.py`), rerun alone: OK. `commands.unit` (`bot/tests`): 163 tests OK, 66 skipped (no discord.py).
- Invariants encoded: no `REPO.md` -> stdout message, exit 2; current/ahead -> only the version line, exit 0; behind -> exit 1 listing numbers above current in name order, target = highest number; kind from the first five lines as a substring, bytes decoded leniently; `stateVersion` parsing quirks (first matching line, zeros decimal, blanks, non-numeric 0, anchored at line start); symlinks by real path, dangling and `NNN-`-less names skipped, any extension; no argument -> exit 1 with stderr; `upgrade-plan.sh` passes through exit codes and names `state-version.py` and the code in its stderr; the `.sh` does not exist.
- Model: states `no-repo-md`, `current`, `ahead`, `behind`; one input; `exits` 0/1/2 each used. A per-test copy of the script beside a per-test `migrations/` (3 files) is what both impls run (overridden `_run_transition`), so the rows never read the repo's migrations.
- Acceptance spec files: none added or edited beyond the model test and unit-style cases above (all run by unittest; no `commands.acceptanceSetup` set).

## Pre-existing tests edited

- `test_state_version.py`: the head-shim case (`test_a_head_that_keeps_writing_after_the_marker_does_not_hide_it`) is removed: it tests a shell pipe the `.py` does not have. Replaced by `test_the_marker_is_a_substring_of_a_longer_line_and_short_files_work` and `test_invalid_utf8_does_not_fail_the_run`, which a wrong port can fail. `test_marker_in_the_first_five_lines_is_required_and_a_later_one_optional` kept (copy now `.py`, run under `sys.executable`).
- `test_upgrade_plan.py`: `COPIED` (`state-version.py`), `run_script` (runs `.py` under `sys.executable`), `test_output_is_only_migration_lines_and_exit_0_while_state_version_exits_1` and `test_nothing_pending_prints_nothing` (call `.py`), `UpgradePlanAllowTest.test_plain_allow_adds_rules_for_the_auto_upgrade_scripts` (expects `Bash(python3 .../state-version.py *)`; the `upgrade-plan.sh` rule stays `bash`). Added `test_a_failing_state_version_is_exit_2_naming_the_script_and_its_code`. Rule: ticket criterion 8 and Scope item 3. The slow-`head` shim case in `test_upgrade_plan.py` (`test_stops_at_the_first_unattended_no...`) is `upgrade-plan.sh`'s own `head`, unchanged.
- Call-only edits (script path to `.py`, `["bash", ...]` to `[sys.executable, ...]`, assertions untouched; ticket Scope item 3): `test_upgrade_auto_migration.py:STATE_VERSION` and its test, `test_task_clones_migration.py:test_template_version_is_the_highest_migration_and_state_version_agrees` (both calls), `test_board_followup_migration.py:test_listed_pending_one_version_below`, `test_board_links_migration.py` (the pending-listing test), `test_board_retro_migration.py:test_listing_headers_and_template`, `test_pass_driver_migration.py` (the listing test), `test_required_checks_migration.py:test_listed_pending_one_version_below_and_template_at_least_its_number`, `test_python_allow_rules_migration.py:Headers.test_state_version_lists_it_as_required_and_upgrade_plan_as_runnable`.

## Doc claims

- `scripts/state-version.py` docstring: the old header with `.sh` changed to `.py` (behavior unchanged; checked by the model rows and `test_state_version.py`).
- `commands/manage.md`, `commands/init.md`, `commands/upgrade.md`, `references/manage/drive.md`: only the script name and call form changed (`grep -rn state-version commands references agents pipelines docs README.md` shows only `.py`).
- `scripts/upgrade-plan.sh` comments and stderr: `state-version.py exited <code>: <output>`, asserted by `test_a_failing_state_version_is_exit_2_naming_the_script_and_its_code`.
- Model test docstring: "both impls read the same three migrations whatever the live repo holds" - `StateVersionModel._run_transition` copies the script beside a fresh `migrations/` per test.

## Pinned outputs

None pinned to what an engine returns; the model pins the `.sh` behavior as the base prints it (`current 3 target 3`, `current 9 target 3`, `current 1 target 3` plus two listing lines, `no REPO.md in <dir>`).

## Mutation checks

`mutation-items.sh` printed: `at 1598c9663e117fa683581ef12476113df7a2eec9 b6cdea4c583dc700`. Breaks ran in the `mutate-272` scratch (never the task checkout); no dependency install needed (stdlib; `codegen` unset). `tree-record.sh` of the task checkout before and after: `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, empty status listing, identical. Every break was reset with `git checkout --` and `git diff --exit-code`.

| item | break (file and change) | alternative / note | failing line |
|---|---|---|---|
| tests/acceptance/test_state_version.py:39 | `state-version.py` missing-REPO `return 2` -> `return 1` | | test_state_version.py:39 |
| tests/acceptance/test_state_version.py:40 | no-REPO message to stderr | | test_state_version.py:40 |
| tests/acceptance/test_state_version.py:48 | claim exit 2: as :39; claim stdout-only: as :40 | | :39, :40 |
| claim tests/acceptance/test_state_version.py:50 message text | `no REPO.md in` -> `no REPO in` | | test_state_version.py:50 |
| tests/acceptance/test_state_version.py:50 | same | | test_state_version.py:50 |
| tests/acceptance/test_state_version.py:52 | claim version line only: `number > current` -> `>=` (lists 002 when current) | | test_state_version.py:56 |
| tests/acceptance/test_state_version.py:56 | `number >= current` | | test_state_version.py:56 |
| tests/acceptance/test_state_version.py:58 | `print` uses `min(current, target)` | claim ahead exit 0: `current >= target` -> `==` fails :39 | test_state_version.py:58 |
| tests/acceptance/test_state_version.py:60 | claim higher numbers only: `>` -> `>=`; claim name order: `reversed(names)`; claim target highest: stop `max` at numbers under 10 | | :69, :69, :68 |
| tests/acceptance/test_state_version.py:68 | target `max` only below 10 | | test_state_version.py:68 |
| tests/acceptance/test_state_version.py:69 | `reversed(names)`; `>=` | | test_state_version.py:69 |
| tests/acceptance/test_state_version.py:73 | claim exit 1: usage `return 1` -> `2`; claim stderr message: print dropped; claim nothing on stdout: print to stdout | | :75, :77, :76 |
| tests/acceptance/test_state_version.py:75 | `return 2` | | test_state_version.py:75 |
| tests/acceptance/test_state_version.py:76 | usage message to stdout | | test_state_version.py:76 |
| tests/acceptance/test_state_version.py:77 | usage message dropped | | test_state_version.py:77 |
| tests/acceptance/test_state_version.py:89 | claim substring: whole-line match (`in text.splitlines()`); claim short files: `text.count("\n") >= 1 and ...` | whole-line is the rejected alternative | test_state_version.py:93 (both) |
| tests/acceptance/test_state_version.py:93 | same | | test_state_version.py:93 |
| tests/acceptance/test_state_version.py:95 | claim first five lines: read only line 1 (`[:1]`) | | test_state_version.py:98 |
| tests/acceptance/test_state_version.py:98 | `[:1]` | | test_state_version.py:98 |
| tests/acceptance/test_state_version.py:100 | strict `decode("utf-8")` | crashes with exit 1, so the helper's stderr check fails first | test_state_version.py:40 (via the :103 call) |
| tests/acceptance/test_state_version.py:103 | strict decode | same | test_state_version.py:40 |
| tests/acceptance/test_state_version.py:107 | `int(match.group(1), 8)` (octal) | rejected alternative | tests/acceptance/test_state_version.py:123 |
| tests/acceptance/test_state_version.py:120 | each row's own break, rows below | | tests/acceptance/test_state_version.py:123 |
| claim tests/acceptance/test_state_version.py:120 no line | `return 0` -> `1 if text.startswith('name') else 0` | | :123 `[no line]` |
| claim tests/acceptance/test_state_version.py:120 non-numeric | `[0-9]+` -> `[0-9a-z]+` | | :123 `[non-numeric]` |
| claim tests/acceptance/test_state_version.py:120 leading zeros 007 | `int(group[:1] or 0)` | also fails 010 | :123 `[leading zeros are decimal]` |
| claim tests/acceptance/test_state_version.py:120 leading zero 010 | `int(group, 8)` (octal reading) | the rejected alternative | :123 `[leading zero on a number that is not octal]` |
| claim tests/acceptance/test_state_version.py:120 first matching line wins | last match wins | | :123 `[first matching line wins]` |
| claim tests/acceptance/test_state_version.py:120 blanks after the colon | ` ?` instead of `[ \t\v\f\r]*` | | :123 `[blanks after the colon]` |
| claim tests/acceptance/test_state_version.py:120 no space | `[ \t\v\f\r]+` | | :123 `[no space after the colon]` |
| claim tests/acceptance/test_state_version.py:120 indented line | `VERSION.search(line)` | | :123 `[an indented line is not the field]` |
| tests/acceptance/test_state_version.py:123 | all of the above | | test_state_version.py:123 |
| tests/acceptance/test_state_version.py:127 | claim real path: `realpath` -> `abspath` | | test_state_version.py:133 |
| tests/acceptance/test_state_version.py:133 | same | | test_state_version.py:133 |
| tests/acceptance/test_state_version.py:135 | claim dangling symlink skipped: drop `os.path.exists`; claim prefix names ignored: regex `[0-9]{3}-` -> `[0-9]{3}` | | :140 (both) |
| tests/acceptance/test_state_version.py:140 | same | | test_state_version.py:140 |
| tests/acceptance/test_state_version.py:142 | claim all three extensions: only `.md` listed | | test_state_version.py:146 |
| tests/acceptance/test_state_version.py:146 | same | | test_state_version.py:146 |
| tests/acceptance/test_state_version.py:150 | `scripts/state-version.sh` created in the scratch | | test_state_version.py:151 |
| tests/acceptance/test_state_version.py:151 | same | | test_state_version.py:151 |
| tests/acceptance/test_state_version_model.py:95 | same file created | | test_state_version_model.py:96 |
| tests/acceptance/test_state_version_model.py:96 | same | | test_state_version_model.py:96 |
| tests/acceptance/test_upgrade_plan.py:112 | `current >= target` -> `>` (nothing pending exits 1) | | test_upgrade_plan.py:112 |
| tests/acceptance/test_upgrade_plan.py:174 | claim exit 2: `exit 2` -> `exit 3`; claim names script: `state-version.sh exited`; claim names the code: `exited 1:` | | :179, :180, :180 |
| tests/acceptance/test_upgrade_plan.py:179 | `exit 3` | | test_upgrade_plan.py:179 |
| tests/acceptance/test_upgrade_plan.py:180 | name or code changed in the message | | test_upgrade_plan.py:180 |
| model rows (`models/state-version.json`, not in the items list) | `current` line prints `now`; `no REPO.md` text changed; exit always 0 | | py tests `current`, `ahead`, `behind`, `no-repo-md`, `behind` fail |

Model rows on the `sh` impl cannot be broken (archived at the base).

## Codegen, build, lint

`codegen`/`build` unset. Lint run piecewise: `bash -n` over `scripts/*.sh migrations/*.sh`, `py_compile` of `bot/*.py scripts/*.py tests/acceptance/*.py`, shellcheck `-S warning` (present, clean), `test_allow_coverage.py` (20 OK), `test_load_budget.py` (8 OK), `migration-check.sh` (exit 0).

## Invariant check

- State upgrades never skipped: no state format changed; the listing stays the one the upgrade runs from. Upheld.
- Rules agree across agents: every `state-version` mention in `commands/`, `references/`, `agents/`, `pipelines/`, `docs/`, `README.md` is `.py`; exit-code statements untouched. Upheld.
- Merging stays gated, Plugin paths stay portable, No owner answer lost: no `gh` call, only `${CLAUDE_PLUGIN_ROOT}` paths, no `bot/` change. Upheld.

## Unverified assumptions added

None added to the ticket.

## Defects fixed in code this ticket adds

None found beyond test shape: an early `test_state_version.py` row for `stateVersion: 007` could not fail under an octal reading; a `010` row was added.

## Out-of-scope findings

- `INVARIANTS.md` "State upgrades are never skipped" Paths list `scripts/*state*.sh, scripts/*state*.py`, so `state-version.py` is covered; the old glob concern in the ticket does not apply to the current file (the owner edits that file; nothing needed).
- Bash `head -5` ignores a read error on a directory migration, and the port treats it as `optional` too; pinned by nothing.

## Verdict
verdict: needs_review
tip: 1598c9663e117fa683581ef12476113df7a2eec9
