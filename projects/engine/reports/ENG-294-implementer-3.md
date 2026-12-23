# ENG-294 implementer report 3

- Ticket: ENG-294 (port upgrade-plan.sh to upgrade-plan.py). Branch `eng-294-port-upgrade-plan`, base `origin/main` 979b61a172808224a5abb6b0e327ca726c43bd92.
- Tip: c4dc707f9485f8fcbd1453b4e82a5934e8e3a06f (one commit on the base).
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-294-port-upgrade-plan (new checkout; no pre-call record or own-commit check needed).

## Files touched

- `scripts/upgrade-plan.py` (new): the port; docstring is the `.sh` header with `.py` names; callees run through `plugin.script_cmd`.
- `scripts/upgrade-plan.sh`: deleted.
- `tests/acceptance/models/upgrade-plan.json` (new): total model, kind `stateful`, exits 0/2/4, origin commit = base tip, 7 states, 3 inputs, 15 transitions.
- `tests/acceptance/test_upgrade_plan_model.py` (new): `ModelCase` with a per-test plugin copy (`scripts/` with the impl plus `state-version.py`, `code-repo.py`, `lock.py`, `plugin.py`, and a `migrations/` the builders fill), so both impls read the same migrations. Lock files are written as JSON. Plus a plain test that `upgrade-plan.sh` is gone and `.py` exists.
- `tests/acceptance/test_upgrade_plan.py`: switched to `.py`; new and replaced tests (below).
- `tests/acceptance/test_python_allow_rules_migration.py`: one call `scripts/upgrade-plan.sh` -> `.py` (found by search).
- `commands/manage.md`: Auto-upgrade step 2 call is `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/upgrade-plan.py" "$FACTORY_DIR" "$PROJECT_DIR"`; the Fallback sentence names `upgrade-plan.py` (the `state-version.py` wording is untouched).
- `commands/upgrade.md`: Writing a migration names `scripts/upgrade-plan.py`.

## Searches

Searched `scripts/`, `bot/`, `hooks/`, `commands/`, `references/`, `agents/`, `pipelines/`, `docs/`, `README.md`, `tests/` for `upgrade-plan`. Remaining hits: `scripts/allow.py` table name (needs no edit), `modelcheck.py` `BASE_NAMES`, the tests above. No reader parses the script's messages. `allow` emits only the `python3` rule now that the `.sh` is gone.

## Tests run

- `python3 -m unittest discover -s tests/acceptance -p 'test_upgrade_plan*.py'`: 50 tests OK (model: 15 transitions x sh and py, plus origin test; `test_upgrade_plan.py`: the rest). The model was written and passing on the live `.sh` (15 transitions, `sh` impl) before the `.py` existed; the origin test failed until the `.sh` was deleted, as intended. After deletion the `sh` impl runs the archive at 979b61a.
- `python3 scripts/test-parallel.py` (full acceptance suite): 134/134 modules passed (run before a rename-only amend of one test name; the two upgrade-plan modules were rerun at the tip: OK).
- `test_load_budget.py` OK, `test_allow_coverage.py` OK, `test_modelcheck.py` OK, `scripts/migration-check.py` ran clean, `py_compile` over `scripts/*.py tests/acceptance/*.py` ok. `bot/tests` unit suite not run (no bot change). shellcheck: no `.sh` file added or changed.
- Invariants encoded: nothing pending exits 0 before any guard or code-repo or lock call (`test_nothing_pending_does_not_consult_the_guard_or_its_callees`); guard rule (repo from code-repo output, project by realpath, lane); listing stops at the first `unattended: no` in the first five lines read as bytes split on `\n`; exit mapping 0/2/4; own `.py` prefix in every error.

## Pre-existing tests edited

- `test_upgrade_plan.py`: `COPIED` names `upgrade-plan.py`; `plan()` runs `.py`; class docstring; `UpgradePlanAllowTest.test_plain_allow_adds_rules_for_the_auto_upgrade_scripts` expects `Bash(python3 .../upgrade-plan.py *)` (ticket Scope 3, `allow` prints no `bash` rule once the `.sh` is gone). Assertions otherwise unchanged. `test_a_head_that_keeps_writing_after_the_marker_does_not_hide_the_stop` (the `slow_shim` over `head -5` case) is replaced, since the `.py` has no pipe: by `test_the_marker_is_found_in_the_first_five_lines_of_any_migration_kind` (longer line, `.md`/`.sh`/`.py`, line 5, lone CR, invalid UTF-8) and `test_a_migration_without_the_marker_in_its_first_five_lines_is_runnable` (no line, line 6, under five lines, marker cut by a line break, invalid UTF-8). `slow_shim` import dropped. `test_errors_exit_2_with_a_message_and_list_no_migration` (one/three args, no REPO.md) is unchanged and still passes. The old `test_a_failing_state_version...` and `test_failed_lock_status...` cases are folded into `test_every_error_names_its_py_callee_after_the_own_prefix_and_keeps_the_callees_stderr` (7 rows).
- `test_python_allow_rules_migration.py`: the plan call names `.py`.

## Pinned outputs (recorded by running the base `.sh`, 979b61a)

- Status line valid JSON but not an object (`[1]`, `1`, `null`, `"text"`): exit 1, stdout empty (Python traceback on stderr); with a holder line before it: exit 1 and that `held ...` line on stdout. Test: `test_a_valid_json_status_line_that_is_not_an_object_ends_with_exit_1_after_the_holders_before_it`. The port lets the same `AttributeError` propagate.
- Listed migration that cannot be read (a directory named `001-d.md`): exit 0, the line printed unchanged, later migrations still listed. Test: `test_a_listed_migration_that_cannot_be_read_is_listed_unchanged`. (A chmod 000 file gave the same result in the probe; it is not in the test, since root would read it.)
- Missing callee: `state-version.py` gives code 2 (`upgrade-plan.sh: state-version.py exited 2: `, empty stdout); `code-repo.py` and `lock.py` missing give the usual exit-2 messages. Rows in the error test.
- Lone `\r` in the first five lines: not a line break (marker found); marker cut by `\n`: not found.

## Doc claims

- `scripts/upgrade-plan.py` docstring: the `.sh` header with `.sh` -> `.py`, otherwise verbatim. Checked against `main`: usage line, exits 0/2/4 as the code returns them.
- `commands/manage.md` and `commands/upgrade.md`: only the script's name and the `python3` call form changed.

## Mutation checks

`mutation-items.sh` line: `at c4dc707f9485f8fcbd1453b4e82a5934e8e3a06f 6b00e1de56b5258b`.

Breaks ran in the `mutate-294` scratch (created with `checkout.sh scratch ... mutate-294 eng-294-port-upgrade-plan eng-294-port-upgrade-plan`, removed after). No provisioning needed (stdlib only; no codegen, no setup). Breaks were applied to `scripts/upgrade-plan.py` (or by adding `scripts/upgrade-plan.sh`, or removing the `.py`), reset with `git checkout -- scripts` and `git diff --exit-code` after each. `tree-record.py` of the task checkout before and after: hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, empty status listing, identical. Test command: `python3 -m unittest test_upgrade_plan test_upgrade_plan_model` in `tests/acceptance`. Line numbers are in `tests/acceptance/test_upgrade_plan.py` unless noted. The model's 15 transitions (both impls) also fail on the breaks marked (model) in the notes below.

| item | break | failing line |
|------|-------|--------------|
| tests/acceptance/test_upgrade_plan.py:101 | scripts/upgrade-plan.py unattended_no: `[:5]` -> `[:1]` | tests/acceptance/test_upgrade_plan.py:118 |
| tests/acceptance/test_upgrade_plan.py:112 | per row, see claims: whole-line match fails rows longer line/.sh/.py/CR; `[:4]` fails the line-5 row; `splitlines()` fails the CR row; strict decode fails the invalid-UTF-8 row; `.md` skipped fails the .md row; only-`.md` check fails the .sh and .py rows | tests/acceptance/test_upgrade_plan.py:118 |
| tests/acceptance/test_upgrade_plan.py:118 | scripts/upgrade-plan.py unattended_no: compare against lines (`"unattended: no" in <list of lines>`) | tests/acceptance/test_upgrade_plan.py:118 |
| tests/acceptance/test_upgrade_plan.py:120 | scripts/upgrade-plan.py unattended_no: `[:5]` -> `[:6]` | tests/acceptance/test_upgrade_plan.py:135 |
| tests/acceptance/test_upgrade_plan.py:129 | per row: `unattended: yes` not in text fails no-line; `[:6]` fails line 6; `len(head) < 5 or ...` fails under-five-lines; head joined with a space fails the cut marker; strict decode fails invalid UTF-8 | tests/acceptance/test_upgrade_plan.py:135 |
| tests/acceptance/test_upgrade_plan.py:134 | scripts/upgrade-plan.py unattended_no: `.decode("utf-8", "replace")` -> `.decode("utf-8")` (crash on invalid bytes) | tests/acceptance/test_upgrade_plan.py:134 |
| tests/acceptance/test_upgrade_plan.py:135 | scripts/upgrade-plan.py unattended_no: `return "unattended: yes" not in ...` | tests/acceptance/test_upgrade_plan.py:135 |
| tests/acceptance/test_upgrade_plan.py:158 | scripts/upgrade-plan.py main: exit-0 branch removed (`code == 99`); and `run("code-repo")` before it | tests/acceptance/test_upgrade_plan.py:163 |
| tests/acceptance/test_upgrade_plan.py:163 | scripts/upgrade-plan.py main: `if code == 0: return 0` -> `if code == 99:` | tests/acceptance/test_upgrade_plan.py:163 |
| tests/acceptance/test_upgrade_plan.py:167 | scripts/upgrade-plan.py main: `if run("code-repo", project)[0] != 0: fail(...)` before the exit-0 branch | tests/acceptance/test_upgrade_plan.py:167 |
| tests/acceptance/test_upgrade_plan.py:169 | scripts/upgrade-plan.py first line `#!/usr/bin/python3`; `scripts/upgrade-plan.sh` added; `current` line printed | tests/acceptance/test_upgrade_plan.py:172 |
| tests/acceptance/test_upgrade_plan.py:172 | scripts/upgrade-plan.py first line -> `#!/usr/bin/python3` | tests/acceptance/test_upgrade_plan.py:172 |
| tests/acceptance/test_upgrade_plan.py:173 | add `scripts/upgrade-plan.sh` | tests/acceptance/test_upgrade_plan.py:173 |
| tests/acceptance/test_upgrade_plan.py:176 | scripts/upgrade-plan.py main: `startswith("current ")` test -> `False` | tests/acceptance/test_upgrade_plan.py:176 |
| tests/acceptance/test_upgrade_plan.py:219 | scripts/upgrade-plan.py main: `os.path.realpath(project)` -> `project` | tests/acceptance/test_upgrade_plan.py:224 |
| tests/acceptance/test_upgrade_plan.py:224 | scripts/upgrade-plan.py main: `os.path.realpath(project)` -> `project` | tests/acceptance/test_upgrade_plan.py:224 |
| tests/acceptance/test_upgrade_plan.py:225 | scripts/upgrade-plan.py main: `startswith("current ")` test -> `False` | tests/acceptance/test_upgrade_plan.py:225 |
| tests/acceptance/test_upgrade_plan.py:227 | scripts/upgrade-plan.py main: repo from `git rev-parse --show-toplevel` of the project (rejected alternative, working); `reversed(locks.splitlines())` | tests/acceptance/test_upgrade_plan.py:236 |
| tests/acceptance/test_upgrade_plan.py:236 | scripts/upgrade-plan.py main: repo from `git rev-parse --show-toplevel` of the project | tests/acceptance/test_upgrade_plan.py:236 |
| tests/acceptance/test_upgrade_plan.py:237 | scripts/upgrade-plan.py guard: `for line in reversed(locks.splitlines())` | tests/acceptance/test_upgrade_plan.py:237 |
| tests/acceptance/test_upgrade_plan.py:257 | scripts/upgrade-plan.py NAME -> `upgrade-plan.sh`; stderr captured; extra stderr line | tests/acceptance/test_upgrade_plan.py:293 |
| tests/acceptance/test_upgrade_plan.py:278 | per row: message code fixed at 1 (state-version fails); missing code 127 (state-version missing); message without project (code-repo fails and missing); `lock status failed` text (lock rows); unreadable line skipped (not JSON); `code not in (0, 2)` on code-repo/lock (missing rows) | tests/acceptance/test_upgrade_plan.py:293 |
| tests/acceptance/test_upgrade_plan.py:293 | scripts/upgrade-plan.py NAME -> `upgrade-plan.sh` | tests/acceptance/test_upgrade_plan.py:293 |
| tests/acceptance/test_upgrade_plan.py:294 | scripts/upgrade-plan.py run: `stderr=subprocess.PIPE` (callee stderr captured) | tests/acceptance/test_upgrade_plan.py:294 |
| tests/acceptance/test_upgrade_plan.py:295 | scripts/upgrade-plan.py main: `print(versions)` before the lock status error | tests/acceptance/test_upgrade_plan.py:295 |
| tests/acceptance/test_upgrade_plan.py:297 | scripts/upgrade-plan.py run: script path built as `<scripts>/<name>.py` instead of `script_cmd` | tests/acceptance/test_upgrade_plan.py:304 |
| tests/acceptance/test_upgrade_plan.py:304 | scripts/upgrade-plan.py run: script path built as `<scripts>/<name>.py` instead of `script_cmd` | tests/acceptance/test_upgrade_plan.py:304 |
| tests/acceptance/test_upgrade_plan.py:311 | scripts/upgrade-plan.py guard: non-object lines skipped; held lines printed after the loop | tests/acceptance/test_upgrade_plan.py:318 |
| tests/acceptance/test_upgrade_plan.py:315 | scripts/upgrade-plan.py guard: `if not isinstance(lock, dict): continue` (fails each of `[1]`, `1`, `null`, `"text"`) | tests/acceptance/test_upgrade_plan.py:318 |
| tests/acceptance/test_upgrade_plan.py:318 | scripts/upgrade-plan.py guard: `if not isinstance(lock, dict): continue` | tests/acceptance/test_upgrade_plan.py:318 |
| tests/acceptance/test_upgrade_plan.py:321 | scripts/upgrade-plan.py guard: held lines collected and printed after the loop | tests/acceptance/test_upgrade_plan.py:321 |
| tests/acceptance/test_upgrade_plan.py:323 | scripts/upgrade-plan.py unattended_no: `except KeyError` instead of `except OSError`; `"unattended: yes" not in` | tests/acceptance/test_upgrade_plan.py:328 |
| tests/acceptance/test_upgrade_plan.py:328 | scripts/upgrade-plan.py unattended_no: `except KeyError` instead of `except OSError` | tests/acceptance/test_upgrade_plan.py:328 |
| tests/acceptance/test_upgrade_plan.py:329 | scripts/upgrade-plan.py unattended_no: `return "unattended: yes" not in ...` | tests/acceptance/test_upgrade_plan.py:329 |
| tests/acceptance/test_upgrade_plan_model.py:205 | add `scripts/upgrade-plan.sh`; remove `scripts/upgrade-plan.py` | tests/acceptance/test_upgrade_plan_model.py:206 |
| tests/acceptance/test_upgrade_plan_model.py:206 | add `scripts/upgrade-plan.sh` | tests/acceptance/test_upgrade_plan_model.py:206 |
| tests/acceptance/test_upgrade_plan_model.py:207 | remove `scripts/upgrade-plan.py` | tests/acceptance/test_upgrade_plan_model.py:207 |
| claim tests/acceptance/test_upgrade_plan.py:101 | the marker is found in the first five lines: scripts/upgrade-plan.py `[:4]` fails the line-5 row; `[:1]` fails line 2 | tests/acceptance/test_upgrade_plan.py:118 |
| claim tests/acceptance/test_upgrade_plan.py:101 | any migration kind (.md, .sh, .py): scripts/upgrade-plan.py only-`.md` check | tests/acceptance/test_upgrade_plan.py:118 |
| claim tests/acceptance/test_upgrade_plan.py:120 | a marker after line 5 or none is runnable: scripts/upgrade-plan.py `[:6]` | tests/acceptance/test_upgrade_plan.py:135 |
| claim tests/acceptance/test_upgrade_plan.py:158 | the guard is not consulted: scripts/upgrade-plan.py exit-0 branch removed | tests/acceptance/test_upgrade_plan.py:163 |
| claim tests/acceptance/test_upgrade_plan.py:158 | the callees are not consulted: scripts/upgrade-plan.py `code-repo` run first | tests/acceptance/test_upgrade_plan.py:167 |
| claim tests/acceptance/test_upgrade_plan.py:169 | python3 shebang: scripts/upgrade-plan.py first line changed | tests/acceptance/test_upgrade_plan.py:172 |
| claim tests/acceptance/test_upgrade_plan.py:169 | no sh left in the tree: add `scripts/upgrade-plan.sh` | tests/acceptance/test_upgrade_plan.py:173 |
| claim tests/acceptance/test_upgrade_plan.py:219 | project compared by realpath: scripts/upgrade-plan.py `project` literal | tests/acceptance/test_upgrade_plan.py:224 |
| claim tests/acceptance/test_upgrade_plan.py:227 | repo compared with the code-repo output: scripts/upgrade-plan.py repo from git toplevel | tests/acceptance/test_upgrade_plan.py:236 |
| claim tests/acceptance/test_upgrade_plan.py:227 | holders print in status order: scripts/upgrade-plan.py `reversed(...)` | tests/acceptance/test_upgrade_plan.py:237 |
| claim tests/acceptance/test_upgrade_plan.py:257 | names its .py callee: scripts/upgrade-plan.py message `lock status failed` / code fixed at 1 | tests/acceptance/test_upgrade_plan.py:293 |
| claim tests/acceptance/test_upgrade_plan.py:257 | after the own prefix: scripts/upgrade-plan.py NAME -> `upgrade-plan.sh` | tests/acceptance/test_upgrade_plan.py:293 |
| claim tests/acceptance/test_upgrade_plan.py:257 | keeps the callee's stderr: scripts/upgrade-plan.py stderr captured | tests/acceptance/test_upgrade_plan.py:294 |
| claim tests/acceptance/test_upgrade_plan.py:297 | runs through script_cmd: scripts/upgrade-plan.py path built as `<name>.py` | tests/acceptance/test_upgrade_plan.py:304 |
| claim tests/acceptance/test_upgrade_plan.py:311 | exit 1: scripts/upgrade-plan.py non-object skipped | tests/acceptance/test_upgrade_plan.py:318 |
| claim tests/acceptance/test_upgrade_plan.py:311 | after the holders before it: scripts/upgrade-plan.py held lines printed after the loop | tests/acceptance/test_upgrade_plan.py:321 |
| claim tests/acceptance/test_upgrade_plan.py:323 | listed unchanged: scripts/upgrade-plan.py `except KeyError` | tests/acceptance/test_upgrade_plan.py:328 |
| claim tests/acceptance/test_upgrade_plan_model.py:205 | the sh is gone: add `scripts/upgrade-plan.sh` | tests/acceptance/test_upgrade_plan_model.py:206 |
| claim tests/acceptance/test_upgrade_plan_model.py:205 | the py exists: remove `scripts/upgrade-plan.py` | tests/acceptance/test_upgrade_plan_model.py:207 |

Further breaks, each failed by the tests named: `len(argv) < 3` (three-arguments row of `test_errors_exit_2...`, line 253, unchanged test); `lane` check dropped (line 200); `lane` only, repo/project ignored (lines 189, 237, model); exit 4 -> 3 (lines 200, 236, model); `current ...` line printed (line 118, 135, 176); no `break` after `stop` (line 92); `print(f"stop {line}")` (lines 92, 118); no `rstrip` (many); phase/mode swapped (lines 190, 201, 237); guard before state-version (line 163); model rows (both impls) fail on the guard, lane, stop, nothing-pending, usage, outside-project, and lock-unusable breaks.

The `mutation-items.sh check` run is below.

## Codegen, build, lint

No codegen or build command. `commands.lint` pieces run: `bash -n` over `migrations/*.sh` (no change), `py_compile` (ok), the two prompt tests (ok), `migration-check.py` (clean); shellcheck skipped (no `.sh` changed; absent locally). One note: this checkout's lint loop `scripts/*.sh` glob matches other scripts, untouched.

## Invariant check

State upgrades never skipped: the unattended-no rule and stop line kept. Rules agree across agents: `manage.md` and `upgrade.md` name `.py` and use the `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/upgrade-plan.py"` form; no other prompt names it. Merging stays gated: no `gh` call. Plugin paths portable: `${CLAUDE_PLUGIN_ROOT}`. No owner answer lost: bot untouched.

## Unverified assumptions added

None beyond the ticket's three. The three are exercised by the real subprocess and real callees in the model, and by stub callees under `.py` names in the error test; the `\r` and byte-split assumption is covered by the lone-CR row.

## Defects fixed in code this ticket adds or changes

None found beyond the above.

## Out-of-scope findings

- `[follow-up ENG-294]` (for BACKLOG.md): a status line that is valid JSON but not an object crashes with exit 1 and a traceback (the `.sh` did the same); consider treating it as the `unreadable lock.py status line` exit 2. Port keeps the base behavior.
- A listed migration that is unreadable is silently listed as runnable even if it holds `unattended: no`; the `.sh` did the same.
- Another agent's `mutate-ENG-290` scratch checkout exists in `worktrees/`; not mine, left alone.

## Verdict
verdict: needs_review
tip: c4dc707f9485f8fcbd1453b4e82a5934e8e3a06f
