# ENG-272 review 6

Branch `eng-272-port-state-version`, tip `1598c9663e117fa683581ef12476113df7a2eec9`, base `origin/main` c4a1099 (merge base is the base tip). First review, full diff (`git diff origin/main...HEAD`, 20 files).

## Blocking findings

1. `scripts/state-version.py:40` - correctness - the REPO.md path is `os.path.join(state, "REPO.md")`. The base used `$dir/REPO.md`. With an empty argument (a prompt call whose `"$FACTORY_DIR"` is an unset shell variable, or `upgrade-plan.sh "" <project>`, which checks only the argument count), the base checks `/REPO.md`, but the port checks `REPO.md` relative to the working directory. Reproduced: in a directory holding `REPO.md` (`stateVersion: 1`), `bash state-version.sh ""` prints `no REPO.md in ` and exits 2, while `python3 state-version.py ""` prints `current 1 target 0` and exits 0. A port must keep the base's behavior (design M7 Behavior rules, ticket Scope item 2), and here an unknown state reads as current. Direction: build the path the way the base did, `repo_md = f"{state}/REPO.md"`, and add a case to `test_state_version.py`. The case first asserts `/REPO.md` does not exist (the data condition), then runs the script with `""` as the argument and `cwd` set to a dir holding `REPO.md` (`stateVersion: 1`). It expects exit 2 and stdout `no REPO.md in `. Before the fix it gets exit 0 with `current 1 target 0`; after the fix, exit 2. The production change it fails on is reverting line 40 to `os.path.join(state, "REPO.md")`.
   criterion: new: An empty `<state-dir>` argument is read as the base read it: the script checks `/REPO.md`, never a `REPO.md` in the working directory, so with none at `/` it prints `no REPO.md in ` and exits 2 even when the working directory holds a `REPO.md`. (`test_state_version.py`)
2. `tests/acceptance/test_state_version.py:89`, `:95`, `:100`, `:142` - convention - the diff adds four test blocks that differ only in input and expected value. Each writes a few migrations with `self.migration` and asserts `self.pending()` equals a list of `<path> <kind>` lines (common.md Tests: such cases are rows in one table; `VersionTest` in the same file already uses a `subTest` table). Direction: merge them into one table test in `KindTest`. Each row is `(name, [(file name, text or bytes, expected kind), ...])`. Each row runs under `self.subTest(name)` with a fresh migrations dir (`shutil.rmtree(self.migrations)` then `os.makedirs(self.migrations)`) and asserts `self.pending()` equals `[f"{path} {kind}" ...]` in row order. Keep the four row names (substring of a longer line and short files; `.py` classified from its first five lines; invalid UTF-8 does not fail the run; `.md`, `.sh` and `.py` all listed), give each row its own claim rows in the mutation record, and leave the pre-existing `test_marker_in_the_first_five_lines_...` untouched.

## Acceptance criteria

1. Model loads, rows pass on both impls, exits 0/1/2 each used, same migrations dir under both, `.sh` absent with a test: **pass**. Evidence:
   - `models/state-version.json` uses 2, 0, 0 and 1.
   - `StateVersionModel._run_transition` copies whichever script it runs (the archived base `.sh` from `_sh_path`, or the live `.py`) into a temp `scripts/` beside a builder-filled `migrations/`.
   - `origin.commit` c4a1099 is the PR base tip.
   - `ModelOriginTest` and `OriginTest` assert the `.sh` is gone.
   - Rows passing comes from the implementer's run; review runs no acceptance tests.
2. Missing/current/ahead/behind outputs and exits: **pass**.
   - `test_state_version.py:48`, `:52` and `:60` cover them.
   - A `>=` break fails `:56` and `:69`.
   - Target from the last pending file: with fixed three-digit names, name order equals number order, so this alternative differs only when nothing is pending. It then fails `:56` and `:58`.
3. Kind as a substring of the first five lines: **pass**.
   - `:81` covers line 5 vs line 6; `:89` covers the longer line, a file without a newline, and an empty file; `:95` covers `.py` migrations with `# required: yes` and `# required: no`; `:100` covers invalid UTF-8.
   - A whole-line match fails `:93` and `:98`; reading only line 1 fails `:86` and `:98`.
4. `stateVersion` parsing: **pass**. `VersionTest` table rows cover no line, non-numeric, `007`, `010`, first match, blanks, no space and indented.
5. Symlinks and extensions: **pass** (`:127`, `:135`, `:142`).
6. No argument: **pass** (`:73`).
7. `upgrade-plan.sh` runs `state-version.py`: **pass**.
   - `COPIED` holds the `.py` and no `.sh`. Existing cases check the listing and the 0/1-then-guard pass-through.
   - The new `test_a_failing_state_version_is_exit_2_naming_the_script_and_its_code` checks exit 2 and `state-version.py exited 7: boom`.
   - At the base, `upgrade-plan.sh` calls `state-version.sh`, which the fake dir lacks, so the listing cases fail there.
8. Tests switched to the `.py`, assertions kept: **pass**. A grep of `tests/` finds no `state-version.sh` except the two absence tests and `origin.path`. The edits are call-only, except the allow rule form and the head-shim case, which the ticket allows.
9. Prompts show the `python3` form and no listed doc names `state-version.sh`: **pass**.
   - The grep of `commands agents pipelines references docs README.md scripts bot hooks templates tests` finds only `.py` names outside the tests above.
   - The `manage.md` exit-code rules, Load state, Auto-upgrade steps 4 and 5, Fallback and New project text are unchanged apart from the name.
10. `test_load_budget.py`, `test_allow_coverage.py`, `commands.lint` and the full suite: **pass** for lint, which I ran: it exits 0, including shellcheck (installed), allow coverage 20 OK, load budget 8 OK and migration-check. The full suite is **unverified** by review (review runs no acceptance suite). The implementer reports 103/103 modules.
11. No INVARIANTS.md regressions: **pass** (below).

## Invariants

- **State upgrades are never skipped** (`scripts/*state*.py`): holds. No REPO.md field, state format or layout changes, and the listing logic matches the base apart from finding 1.
- **Rules agree across agents** (`commands/**`, `references/**`): holds. Every statement of the call and its exits names the `.py` and is otherwise unchanged.
- **Merging stays gated** (`scripts/**`): holds; no `gh` call.
- **Plugin paths stay portable** (`commands/**`): holds; only `${CLAUDE_PLUGIN_ROOT}` paths.
- **No owner answer is lost**: not touched.

The spec-checklist items for these paths hold. Key surfaces are unchanged. Nothing out of scope is implemented, and no constant was invented.

## Mutation record

`mutation-items.sh check <task checkout> origin/main ENG-272-implementer-5.md` printed only `skipped tests/acceptance/models/state-version.json: unrecognized test file kind` and exited 0, with the hash current. No acceptance-test report of this ticket exists, so I passed no `--skip-hash` or `--skip-item`. Reading each failing line: each points at the item's own assertion. The exceptions are the strict-decode breaks at `:100` and `:103`, which fail on the helper's stderr assertion `:40`. That assertion does check the claim "does not fail the run", since a crash writes a traceback.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so the bot did not run.

## Non-blocking notes

- **Mutation record format:** most name claims sit inside item rows (`:48`, `:52`, `:60`, `:73`, `:89`, `:95`, `:127`, `:135`, `:142`, `test_upgrade_plan.py:174`) instead of separate rows whose first cell is `claim <file:line>`. Each claim does have a break and a real failing assertion. Use separate claim rows when the record is redone for finding 2.
- **Unreadable REPO.md** (outside any production path I found): the base exits 2 (`sed: can't read`), but the port raises `PermissionError` and exits 1. Callers read exit 1 as "behind with nothing listed" rather than "unknown". Reproduced with `chmod 000 REPO.md`. Worth a BACKLOG `[follow-up ENG-272]` or a matching `except OSError` exit 2 while fixing finding 1.
- **Unreadable plugin `migrations/` dir:** the base prints `current 1 target 0` and exits 0, but the port's `os.listdir` raises and exits 1. A plugin checkout cannot normally produce this; note only.
- **Migration order:** the port sorts by code point, while bash globbing sorted by locale collation. This matters only for names that share a three-digit prefix, and the ticket's Unverified assumptions already state it.
- **`UpgradePlanAllowTest`:** the expected rule changed to `Bash(python3 .../state-version.py *)`, which the ticket allows. It has no break in the record. It can fail: dropping `("state-version", " *")` from the `allow.py:58` table fails both `assertIn`s.
- **Duplicate absence test:** the "live `.sh` is gone" test exists in both test files. Criterion 1 names both, and `test_allow_model.py:102` is the sibling for the model-file copy.

## Coverage

- **Reviewed:** all 20 changed files.
  - Scripts: `scripts/state-version.py` against the deleted base `.sh` (each branch traced), `upgrade-plan.sh` and `migration-check.sh`.
  - Prompts: `commands/manage.md`, `upgrade.md` and `init.md`, and `references/manage/drive.md`.
  - Model: `models/state-version.json` and `test_state_version_model.py`, against `modelcheck.py` `_generate`, `_sh_path` and `_run_transition`.
  - Tests: `test_state_version.py`, `test_upgrade_plan.py`, and the eight call-only migration test edits.
- **Siblings compared:** `test_allow_model.py` (model test layout), `scripts/gate-skip.py:186` and `scripts/link.py:309` (stderr message style), and `scripts/allow.py` (docstring header style).
- **Probes:** in temp dirs, I compared base `.sh` and port `.py` on an empty argument, an unreadable REPO.md, and an unreadable migrations dir.
- **Review checklist:** Every diff, Scripts and Engine prompts were applied. There is no git command or destructive step in the changed scripts. The `upgrade-plan.sh` `python3` call relies on `PATH` as the other shell scripts' `python3` calls do; the design prescribes it.
- **Not run:** UI inspection, because `commands.preview` is empty and there is no UI. The LSP tool is not available. I did not run the acceptance suite or the model tests (review rule).

## Required fixes

- [ ] scripts/state-version.py:40 - build the REPO.md path as the base did, `repo_md = f"{state}/REPO.md"`, and add a `test_state_version.py` case. The case asserts `/REPO.md` does not exist, then runs the script with `""` as the argument and `cwd` set to a dir holding `REPO.md` (`stateVersion: 1`), expecting exit 2 and stdout exactly `no REPO.md in `. The current code gives exit 0 with `current 1 target 0`. The production change it fails on is reverting line 40 to `os.path.join(state, "REPO.md")`.
  criterion: new: An empty `<state-dir>` argument is read as the base read it: the script checks `/REPO.md`, never a `REPO.md` in the working directory, so with none at `/` it prints `no REPO.md in ` and exits 2 even when the working directory holds a `REPO.md`. (`test_state_version.py`)
- [ ] tests/acceptance/test_state_version.py:89 - merge the added blocks at `:89`, `:95`, `:100` and `:142` into one `KindTest` table test. Rows are `(name, [(file name, text or bytes, expected kind), ...])`, each under `self.subTest(name)`, with the migrations dir recreated per row (`shutil.rmtree` and `os.makedirs`), asserting `self.pending()` equals the `<realpath> <kind>` lines in row order. Keep the four case names as row names, and record one claim row per row in the mutation record.

## Verdict
verdict: REQUEST_CHANGES
tip: 1598c9663e117fa683581ef12476113df7a2eec9
text-only: no
