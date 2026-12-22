# ENG-272: Port state-version.sh to state-version.py

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M7
- **Priority**: high
- **Risk**: standard
- **Invariants**: State upgrades are never skipped (Paths include `scripts/*state*.sh`, which matches `scripts/state-version.sh`; the ticket changes no state format and the migration listing it ports decides what the upgrade runs); Rules agree across agents (Paths include `commands/**`, `references/**`; the call line is stated in several prompts); No owner answer is lost (Paths include `bot/**`; no change there, the search only found no caller); Merging stays gated (Paths include `scripts/**`; no script step calls `gh`); Plugin paths stay portable (Paths include `commands/**`)
- **Unverified assumptions**: the archived tree the `sh` model impl runs (`git archive <commit> scripts`) holds only `scripts/`, so the old `state-version.sh`, which reads `<its dir>/../migrations`, sees no migrations there unless the model's builder places some beside it (the model test must provide the migrations dir for both impls); bash's glob order for `migrations/[0-9][0-9][0-9]-*` follows the locale's collation, and the model and tests use names whose order is the same under C and the common UTF-8 locales (distinct three-digit numbers)
- **LOC estimate**: 35 (`scripts/state-version.py` about 35: REPO.md `stateVersion` read, migration listing, `head -5` kind check, exit mapping; the `upgrade-plan.sh` call line and message about 4; prompt call lines about 6; tests, the model JSON, and docstring excluded)
- **Depends on**: ENG-264, ENG-266, ENG-268
- **On merge**: none
- **Source**: M7.1, M7.2, M7.6; `design/M7.md` Behavior rules "port of `<name>`" and Contracts ("Script names in other scripts' output"); `plans/M7.md` row I and the port recipe

## Context

`state-version.sh` compares a state dir's `REPO.md` `stateVersion` with the plugin's `migrations/` and lists the pending migrations with their `required|optional` kind, read from each file's first five lines. This ticket ports it to `state-version.py` by the M7 port recipe (model first, then `.py`, then callers, then delete the `.sh`), keeping every output line and exit code, including that a `.py` migration is classified from its first five lines like any other. Its one shell caller, `upgrade-plan.sh`, is edited here so it runs the `.py` before the `.sh` is deleted.

## Scope

Pointers are to where to look; the milestone design owns the contract names, and ENG-264 (model checker) is used in its end state. The script calls no other script, so it needs no `script_cmd`.

1. **Model, on the live `.sh` first.** New `tests/acceptance/models/state-version.json` and `tests/acceptance/test_state_version_model.py` (`from modelcheck import ModelCase`, class with `MODEL = "state-version"`), written and passing on the live `scripts/state-version.sh` before the `.py` exists. `script` is `state-version`, `kind` is `one-shot`, `origin.path` is `scripts/state-version.sh`, `origin.commit` is the PR's base tip (`origin/main` when the work starts, advanced when the branch is rebased; review checks it), and `exits` is `0`, `1`, `2`. States, inputs, and rows are the implementer's, within these rules:
   - The header's three outcomes each have a state: `REPO.md` missing, state current (nothing pending), state behind (pending migrations listed). The model is total over the states and inputs it declares; a world it does not declare is pinned by a plain test, not an `impossible` entry.
   - The script reads `../migrations` relative to its own file, and the archived tree for the `sh` impl holds only `scripts/` (Unverified assumptions). Every row that depends on which migrations exist is built so both impls read the same migrations dir (for example through the checker's per-class path override, with a per-scratch copy of the script beside a `migrations/` dir the builder fills). A row that ran against the live repo's own migrations would change whenever a migration is added.
   - Stdout patterns match absolute paths as `\S+/migrations/`, never a literal root.
2. **`scripts/state-version.py`** (new, stdlib only, `#!/usr/bin/env python3`, run as `python3 <path>`). The docstring is the old header with every `state-version.sh` changed to `state-version.py`. Behavior is the base's, quirks kept (the design: a port never fixes behavior):
   - `REPO.md` missing in the state dir: stdout `no REPO.md in <dir>` (stdout, not stderr), exit 2.
   - `stateVersion`: the first line of `REPO.md` that starts with `stateVersion:` followed by optional blanks and digits gives the current version (leading zeros read as decimal); no such line, or a non-numeric value, is version 0.
   - Migrations: every entry of the plugin's `migrations/` (the dir beside `scripts/`, found from the script's own location) whose name starts with three digits and a `-`, whatever its extension, in name order. The target is the highest leading number. An entry whose number exceeds the current version is pending. A dangling symlink is skipped.
   - Kind: `required` when the substring `required: yes` occurs in the file's first five lines (a substring of that text, not a whole-line match); otherwise `optional`. A migration is read as bytes decoded without failing on invalid UTF-8.
   - Output: `current <n> target <m>`, then one line per pending migration, `<realpath of the file> required|optional`, nothing else. Exit 0 when the current version is at or above the target, 1 when behind.
   - A call with no argument exits 1 with a message on stderr (the base's unbound-variable failure under `set -u`; the header does not document it). It is pinned by a plain test, not the model.
3. **Callers**, per the port recipe:
   - Delete `scripts/state-version.sh`.
   - Prompt call lines, each becoming `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/state-version.py" "$FACTORY_DIR"` where a call is shown: `commands/manage.md` (Load state's code block and Re-run in Auto-upgrade step 5); `commands/upgrade.md` (the state-version call in the first call block); `commands/init.md` (the sentence that runs it and checks exit 1). Prose that names the script by file name changes to the `.py` name: `commands/manage.md` (the exit-1 sentence, Auto-upgrade step 4's "version `state-version.sh` reports", the Fallback sentence naming a denied `upgrade-plan.sh` or `state-version.sh` call, and New project's "Load state's `state-version.sh` exit 2"), and `references/manage/drive.md` (the failed first `state-version.sh` call). The `manage.md` and `drive.md` edits keep each file under its load-budget cap.
   - `scripts/upgrade-plan.sh`, the shell caller: its call line runs `python3 "$scripts/state-version.py"` (a new file, item 2; the call is the only line that executes the script; `set -euo pipefail` and the `code=$?` capture keep their shape), its stderr message `state-version.sh exited <code>` names `state-version.py`, and its header comments that name the script change to `.py`. No reader of that stderr line exists (searched `scripts/`, `bot/`, `hooks/`, `commands/`, `references/`, the tests: none parses it), so no both-forms parser is needed.
   - `scripts/migration-check.sh`, header comment "as scripts/state-version.sh reads it": names `.py`. (Comment only; that script's own port is a later ticket.)
   - Tests that run the script switch to `scripts/state-version.py` (new), run under `sys.executable` (or through `Scratch.run`), assertions kept. Every test that runs it or copies it or names it in an expected string. Examples found: `test_state_version.py` (the copy into the fake plugin dir and the `bash` call), `test_upgrade_plan.py` (`COPIED` and the two `run_script("state-version.sh", ...)` cases; `run_script` runs a `.py` name under `sys.executable` and a `.sh` name under `bash`; `UpgradePlanAllowTest` expects the `bash .../state-version.sh *` rule, which `allow` no longer prints once the `.sh` is gone, so it expects the `python3 .../state-version.py *` rule instead, and the `upgrade-plan.sh` rule stays in its `bash` form), `test_upgrade_auto_migration.py` (`STATE_VERSION`), `test_task_clones_migration.py` (the two calls in the template-version test), and the migration tests that call it before and after a migration (`test_board_followup_migration.py`, `test_board_links_migration.py`, `test_board_retro_migration.py`, `test_pass_driver_migration.py`, `test_required_checks_migration.py`, `test_python_allow_rules_migration.py` (its `Headers` case calls the script and asserts the listed migration is `required`; the assertion stays, the call runs the `.py`)). The implementer finds every other one by searching `tests/` and lists each edited test.
   - `test_state_version.py`'s second case runs the script under a slowed `head` shim, a test of a shell pipe that the `.py` does not have. It is replaced by a case a wrong port could fail (the marker on line 5 vs line 6 stays in the first case; add the marker as a substring of a longer line, and a file shorter than five lines), or kept only if it can fail against the `.py`; the implementer says which in the report.
   - Frozen and untouched: `migrations/*.sh` and `migrations/*.md` (searched: none names `state-version`). Documents and templates (`docs/`, `README.md`, `CLAUDE.md`, `templates/`, `bot/`, `hooks/`, `.github/`) do not name the script (searched, no match).
   - The `allow` table needs no edit (it already emits the `python3` rule for every name and drops the `bash` rule once the `.sh` is gone). `test_allow_coverage.py` needs none: the prompt calls become `python3` calls covered by that rule.
   - Python callers: none exist (searched `scripts/*.py`, `bot/`, `hooks/`).
4. **Tests added.** In `test_state_version.py` (the criteria below) and `test_state_version_model.py`.

**Out of scope:** porting `upgrade-plan` (a later ticket; it keeps its `.sh` and its other content); `migration-check`; migration 020 and the `.py` migration dispatch in `upgrade.md` (ENG-268), though this port's listing must classify a `.py` migration; `INVARIANTS.md` (its `scripts/*state*.sh` glob stops matching `state-version.py`; the owner edits that file, and the report names it); `migrations/*.sh`, `migrations/*.md`; any change to `stateVersion` or migration numbering.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `models/state-version.json` loads, every row passes on the `sh` impl (the live file until it is deleted, then the archive at `origin.commit`) and on the `py` impl, `exits` is `0`, `1`, `2` and each is used, and rows depending on pending migrations read the same migrations dir under both impls. `scripts/state-version.sh` does not exist; a test fails if it does, since a live copy would be run in place of the archived one. (`test_state_version_model.py`, `test_state_version.py`)
- [ ] With `REPO.md` missing the script prints `no REPO.md in <dir>` on stdout and nothing on stderr and exits 2; with the state current it prints only `current <n> target <m>` and exits 0 (also when the state is ahead of the target); behind, it prints that line and one `<realpath> required|optional` line per migration whose number exceeds the current version, in name order, and exits 1. A test fails if a migration at or below the current version is listed, or if the target is taken from the last pending file rather than the highest number. (`test_state_version.py`)
- [ ] Kind is read from the first five lines as a substring: `required: yes` on line 5 is `required`; on line 6 `optional`; inside a longer line (`not required: yesterday` style) is `required`; a file under five lines works; a `.py` migration whose `# required: yes` comment sits in its first five lines (after a shebang line) is `required`, and one with `# required: no` is `optional`; a migration with invalid UTF-8 bytes does not fail the run. A test fails under a whole-line match and under reading only line 1. (`test_state_version.py`)
- [ ] `stateVersion` parsing: no `stateVersion:` line, or a non-numeric value, is version 0; a value with leading zeros (`stateVersion: 007`) is 7; the first matching line wins when two exist; blanks after the colon are accepted. (`test_state_version.py`)
- [ ] Symlinks and extensions: a migration reached through a symlink is printed by its real path; a dangling symlink is skipped; `.md`, `.sh`, and `.py` migrations are all listed; an entry whose name lacks the `NNN-` prefix is ignored. (`test_state_version.py`)
- [ ] A call with no argument exits 1 with a non-empty stderr and nothing on stdout. (`test_state_version.py`)
- [ ] `upgrade-plan.sh` runs `state-version.py`: in a fake plugin dir holding `upgrade-plan.sh`, `state-version.py`, `lock.sh`, and `code-repo.sh` (and no `state-version.sh`), its pending listing and each exit code it passes through (0 current, 1 behind then the guard, a failing call as exit 2 with stderr naming `state-version.py` and the code) match the base's for the same inputs. At the base the same setup cannot find the callee. (`test_upgrade_plan.py`)
- [ ] Every test that ran `scripts/state-version.sh` runs `scripts/state-version.py` and keeps its assertions, except `UpgradePlanAllowTest`'s expected rule form and the head-shim case of `test_state_version.py`. The implementer lists every test it edits. (respec 1) (suite)
- [ ] Every prompt that showed the call shows the `python3` form with `state-version.py`, and no `commands/`, `agents/`, `pipelines/`, `references/`, `docs/` file or `README.md` names `state-version.sh`, with every other statement in those files still true (the exit-code rules, "Load state", and the fallback text). (review reads these)
- [ ] `test_load_budget.py`, `test_allow_coverage.py`, `commands.lint`, and the full acceptance suite pass.
- [ ] An empty `<state-dir>` argument is read as the base read it: the script checks `/REPO.md`, never a `REPO.md` in the working directory, so with none at `/` it prints `no REPO.md in ` and exits 2 even when the working directory holds a `REPO.md`. (`test_state_version.py`) (rework 1)
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-12-22

- Underspecified: the Scope item 3 test examples omitted `test_python_allow_rules_migration.py`, which runs `state-version.sh` and would fail once the `.sh` is deleted.
- Changed: added it to the examples (pattern search of `tests/`, `scripts/`, `commands/`, `references/` for `state-version` found no other unlisted site) and tagged criterion 8.
- No branch work exists yet.

## Rework 1 - 2026-12-22 (review)
Source: reports/ENG-272-review-6.md; passed tips: none; bounced tip: 1598c9663e117fa683581ef12476113df7a2eec9

### Required fixes
- [x] scripts/state-version.py:40 - build the REPO.md path as the base did, `repo_md = f"{state}/REPO.md"`, and add a `test_state_version.py` case. The case asserts `/REPO.md` does not exist, then runs the script with `""` as the argument and `cwd` set to a dir holding `REPO.md` (`stateVersion: 1`), expecting exit 2 and stdout exactly `no REPO.md in `. The current code gives exit 0 with `current 1 target 0`. The production change it fails on is reverting line 40 to `os.path.join(state, "REPO.md")`.
  criterion: new: An empty `<state-dir>` argument is read as the base read it: the script checks `/REPO.md`, never a `REPO.md` in the working directory, so with none at `/` it prints `no REPO.md in ` and exits 2 even when the working directory holds a `REPO.md`. (`test_state_version.py`)
- [x] tests/acceptance/test_state_version.py:89 - merge the added blocks at `:89`, `:95`, `:100` and `:142` into one `KindTest` table test. Rows are `(name, [(file name, text or bytes, expected kind), ...])`, each under `self.subTest(name)`, with the migrations dir recreated per row (`shutil.rmtree` and `os.makedirs`), asserting `self.pending()` equals the `<realpath> <kind>` lines in row order. Keep the four case names as row names, and record one claim row per row in the mutation record.
