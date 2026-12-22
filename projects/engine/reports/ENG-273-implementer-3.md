# ENG-273 implementer report

- Ticket: ENG-273 (Port graph.sh to graph.py with a state machine model)
- Branch: `eng-273-port-graph`
- Tip: `d1fdd6a01779080aa85279718567dac09a44c5d2`
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-273-port-graph`
- Base: `origin/main` at `c4a1099df1b306d8d2d0c2dd2762187f0e46f759`. The model's `origin.commit` is that SHA.

The commits follow the port recipe order:
1. `4028660`: the model and its test, which pass on the live `graph.sh`.
2. `df277c6`: `graph.py`.
3. `6766148`: every caller switched and `graph.sh` deleted.
4. `d1fdd6a`: docstring wording.

Checkout: `checkout.sh task` reused the existing checkout and printed `c4a1099…`. It had no `origin/eng-273-port-graph` ref, so I took no pre-call record and ran no own-commit check (common.md Skips).

## Files touched

- `scripts/graph.py`: new. A stdlib port of graph.sh. Its docstring is the old header with `graph.sh` changed to `graph.py`.
- `scripts/graph.sh`: deleted.
- `tests/acceptance/models/graph.json`: new. The total model: 17 states, 39 inputs, 242 transitions, 117 impossible entries.
- `tests/acceptance/test_graph_model.py`: new. `GraphModel(ModelCase)`, plus `ModelOriginTest.test_the_live_graph_sh_is_gone`.
- `scripts/babysit-start.sh`, `scripts/rebase.sh`: the `list` call runs `python3 "$here/graph.py"`. The failure text and the header comment name `graph.py`.
- `scripts/checkout.sh`: in `read_rows`, only the interpreter and file name changed (`python3 "$scripts/graph.py"`). The `|| die 1 "cannot read rows of $f"` branch is unchanged.
- Message, docstring, and comment text changed from `graph.sh` to `graph.py`, with no logic change, in:
  - `scripts/gate.py`, `scripts/rebases.py`, `scripts/reconcile.py`, `scripts/refresh.py`, `scripts/rework.py`
  - `scripts/control.py`, `scripts/driver-handoff.py`, `scripts/run-pass.py`, `scripts/runlog.py`
  - `scripts/automerge.py`, `scripts/merge.sh`
- `commands/manage.md`: the Graph call line is now `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/graph.py" ...`. "`graph.py` refuses a `|`" and "`graph.py archive <id>`" changed too.
- `agents/tech-lead.md`: the `get <id>` call now uses `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/graph.py`.
- `pipelines/debug.md`: the `graph.py add` line.
- `references/manage/rework.md`: both mentions.
- `templates/TASK-GRAPH.md`: the two header mentions. This is comment text, so no migration.
- `tests/acceptance/fixture.py` (`add_row`) and these tests: path `scripts/graph.sh` changed to `scripts/graph.py`, nothing else.
  - `test_checkout.py`, `test_checkout_model.py`, `test_fixture.py`, `test_gate.py`, `test_gate_skip.py`
  - `test_graph.py`, `test_next.py`, `test_rebases.py`, `test_rework.py`, `test_runlog.py`
- `tests/acceptance/test_run_pass.py`: the graph stubs are now `graph.py` Python stubs (details below).
- `tests/acceptance/test_reconcile.py`: the injected failure is a plugin-copy `graph.py` stub (details below).
- `tests/acceptance/test_rebase.py`: the message regex reads `graph\.py list: `.
- `tests/acceptance/test_task_clones_migration.py`: it asserts the rule for whichever graph file exists.

Size: `graph.py` is 347 lines, about 280 without the docstring and blank lines. The ticket estimated 170. The extra lines reproduce gawk's `-v` escapes and its numeric id comparison byte for byte, as Scope item 2 requires.

## Tests run

- `test_graph_model.GraphModel` with `graph.py` moved out of `scripts/`, before step 2: 242 tests, OK. This is the `sh` impl on the live `graph.sh`.
- `test_graph_model` with both impls: 484 tests, OK. At the final tip (after the `.sh` was deleted), `test_graph_model test_graph` passes. There the `sh` impl comes from `old_scripts(c4a1099…)`.
- Invariants the model encodes:
  - Each command's exit, stdout, and stderr lines.
  - Whole-file bytes of TASK-GRAPH.md and ARCHIVE.md after every command. A failed command leaves both byte-identical.
  - The value check comes before the command check, and the file check before both.
  - The rework guard runs before the column check (`rework-no-file` carries `nope=x`).
  - The last `status=` decides the guard.
  - Fences of either kind, and a closing fence of the other kind does not close.
  - The last duplicate id wins for get, set, and archive.
  - A symlinked graph stays a link and its target changes. Bytes that are not valid UTF-8 survive, and a newline is added at the end of the file, as at the base.
  - The `\t` and `\\` escapes reach the cell as a tab and one backslash.
- `scripts/test-parallel.sh` (full acceptance suite): 100/103 modules passed.
  - `test_rebase` failed on its `graph\.sh list:` message regex. I fixed it (see "Pre-existing tests edited"), and `test_rebase` then passed (38 tests).
  - `test_drive_loop.PassDriverTest.test_driver_env_and_claude_args` (5 subtests) and `test_take_request…test_a_leftover_of_a_running_process_is_left_alone` failed. They fail the same way at the base: I ran both in a scratch checkout of `origin/main` (`base-ENG-273`, since removed). Both are sandbox effects: the session's plugin settings, and a PermissionError the sandbox does not raise. Not caused by this change.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 163 tests, OK, 66 skipped. The skips are discord.py, which REPO.md `## Tooling gaps` names.
- Differential check (scratch script, not committed): `graph.sh` and `graph.py` ran over 17 worlds × 37 argvs, 638 cases. All matched: exit, stdout, stderr, graph bytes, and ARCHIVE.md bytes. awk's own `awk: warning` lines were filtered out. The cases include escapes, a `\x1f` in an argument, numeric-looking ids, `\\|` cells, a header with no separator, and invalid UTF-8.

### Acceptance spec files added or edited

Each command was run alone from the checkout, through `run.sh` (`commands.acceptanceSetup` is empty):

- `test_graph_model.py`: `PYTHONPATH=tests/acceptance python3 -m unittest test_graph_model`. OK, 485 tests at the final tip.
- `test_reconcile.py`: `python3 -m unittest test_reconcile` from `tests/acceptance`. 23 tests, OK.
- `test_run_pass.py`: `python3 -m unittest test_run_pass` from `tests/acceptance`. 123 tests, OK.
- `test_rebase.py`: `PYTHONPATH=tests/acceptance python3 -m unittest test_rebase`. 38 tests, OK.
- `test_task_clones_migration.py`: passed inside the full suite run and under break 4's control.
- The path-only edits passed inside the full suite run.

## Pre-existing tests edited

- `tests/acceptance/test_run_pass.py:test_bounce_sets_row_once`, `:test_graph_failure`, and `logging_plugin`: the `fake_plugin("graph.sh", <bash>)` stubs became `fake_plugin("graph.py", <python>)`. They log the same lines and fail the same calls, then exec the real `graph.py` (`GRAPH_EXEC`).
  - `test_graph_set_fails_after_entry`'s `graph_body` snippet is now Python: `if 'status=in_review' in sys.argv[1:]: sys.exit(1)`.
  - Assertions are unchanged.
  - Rule: Scope item 3, "Tests that stub the script".
- `tests/acceptance/test_run_pass.py:test_a_failed_py_callee_is_named_by_its_sh_name`: `os.remove(<name>.sh)` now runs only when the file exists, since `graph.sh` is gone from the plugin copy. Its assertions are unchanged. Rule: the same item (stubs the `.py` path reaches).
- `tests/acceptance/test_reconcile.py:test_a_write_failure_stops_with_completed_lines_and_a_rerun_finishes`: the `bash` PATH shim no longer reaches the call. It became a plugin copy whose `graph.py` exits non-zero on `set T-2` and execs the real script otherwise. `run_` gained a `script=` keyword. The assertion `graph.sh set T-2` became `graph.py set T-2`. Rule: Scope item 3, which names this test.
- `tests/acceptance/test_rebase.py:test_unreadable_graph_fails_before_any_push`: the regex `^failed B: graph\.sh list: ` became `graph\.py`. Rule: criterion 9 ("exits as at the base with a message that names graph.py") and criterion 8 (message text exempt).
- `tests/acceptance/test_task_clones_migration.py:test_opt_in_detection_one_case_per_rule_shape`: `assertIn(self.rule("graph.sh"), allow)` now asserts the bash rule while `scripts/graph.sh` exists, else `Bash(python3 <scripts>/graph.py *)`. Rule: Scope item 3 (test_task_clones_migration).
- The `"scripts/graph.sh"` → `"scripts/graph.py"` path edits in the files listed above. Rule: Scope item 3 (check lists in tests).

## Doc claims

- The `graph.py` module docstring is the old header with `graph.sh` changed to `graph.py`, so it states nothing new. I diffed it against the `.sh` header with the name substituted, and the diff was empty.
- `graph.py:awk_value`: "`s` with awk string escapes replaced, as gawk replaces them in a `-v` value: `\t` is a tab, `\\` one backslash, up to three octal or two `\x` hex digits a byte, any other escaped byte itself, and a trailing backslash is dropped."
  - True per `awk_value`: the `SIMPLE_ESCAPES` branch, the octal loop (`n < 3`), the `\x` branch (1 or 2 hex digits), the `else` branch, and `if not c: break`.
  - The gawk behavior was checked against gawk 5.2.1: `'a\101b'`→`aAb`, `'a\x414b'`→`aA4b`, `'a\qb'`→`aqb`, `'a\'`→`a`.
  - `\"`, `\/`, `\a`, `\b`, `\f`, `\n`, `\r`, `\v` are in `SIMPLE_ESCAPES` too.
- `graph.py:awk_equal`: "`==` as gawk compares two values that may look numeric: as numbers when both do (NaN equal to NaN), else as bytes." True per `awk_equal` and `NUMBER`. On gawk: `1.0` matched `1`, `+inf` matched `+INF`, and `+nan` matched `-nan` (differential runs).
- `graph.py:id_matches`: "as numbers when both look numeric and the cell had no blanks around it and no `\|` (gawk keeps an unchanged field numeric)". True per `id_matches`. On gawk: `|1.0|` matched `get 1`, while `| 1.0 |` printed `no row: 1`.
- `graph.py:Table`: "the first `| id |` line is the header, the line after it is skipped, and every later line starting with `|` is a row". True per `Table.__init__`: `not self.ncol and HEADER.match`, `nr > self.hdr + 1`, `text.startswith(b"|")`.
- `graph.py:Table.add` comment: "A header with no separator line: the row is dropped and an empty line takes the separator's place." True per the `else: self.lines.append(b"")` branch. It matched graph.sh on the `nosep` world (`| id | title |`) with `add id=N-1 title=New`.
- `graph.py:rework_guard`: "Raises Failed unless the row's ticket allows status=rework (the module docstring's rule)." True per `rework_guard`.
- `graph.py:check_args`: "The row id and the col=value arguments; raises Failed on a usage error." True per `check_args`.
- `test_graph_model.py` module docstring. True per `build` and `holds`:
  - A state is the TASK-GRAPH.md bytes (through the link in the linked states) plus the ARCHIVE.md bytes or its absence.
  - Builders write those bytes and the R-* tickets.
  - Predicates compare both files whole, plus the link.
- `test_reconcile.py` comment: "A plugin copy whose graph.py fails T-2's set and runs every other call." True per the stub text in that test.
- `test_run_pass.py:logging_plugin` docstring: "A plugin copy whose graph.py and checkout.sh log calls…". True per the stub.
- Caller text changes are name swaps only (`graph.sh` → `graph.py`), and each names the callee.

## Pinned outputs

None. The model pins graph.sh's own behavior: every transition passes on the `sh` impl.

## Mutation checks

at d1fdd6a01779080aa85279718567dac09a44c5d2 c404099261eea28a

| item | break | failed at |
|------|-------|-----------|
| tests/acceptance/test_graph_model.py:366 | `scripts/graph.sh` restored from `origin/main` in the scratch | tests/acceptance/test_graph_model.py:367 |
| claim tests/acceptance/test_graph_model.py:366 | claim "the live graph.sh is gone"; break: `scripts/graph.sh` restored from `origin/main` | tests/acceptance/test_graph_model.py:367 |
| tests/acceptance/test_graph_model.py:367 | `scripts/graph.sh` restored from `origin/main` | tests/acceptance/test_graph_model.py:367 |
| tests/acceptance/test_rebase.py:514 | `scripts/rebase.sh:326` `stop failed 1 0 "graph.py list: …"` → `"graph.sh list: …"` | tests/acceptance/test_rebase.py:514 |
| tests/acceptance/test_reconcile.py:219 | `scripts/reconcile.py:348` `WriteFailed("graph.py %s failed: …")` → `"graph.sh %s failed: …"` (the returncode and stdout asserts above it pass) | tests/acceptance/test_reconcile.py:219 |
| tests/acceptance/test_task_clones_migration.py:733 | `scripts/allow.py:56` `("graph", " *")` dropped from `BASE`, so no `python3 …/graph.py *` rule is written (line 732's checkout rule still passes) | tests/acceptance/test_task_clones_migration.py:733 |

I also ran breaks for the choices the criteria name: each break is the rejected alternative, written as a working implementation in `scripts/graph.py`, then `-k test_py_` over `test_graph_model.py`.
- **Values stored as typed** (criterion 3): `values = list(rest)`. Failed: `test_py_table_set`, `test_py_dupes_set`, `test_py_linked_set`.
- **Strict UTF-8 decode of the graph** (criterion 4): `f.read().decode("utf-8").encode()`. Failed: `test_py_linked_get`, `test_py_linked_set`, `test_py_linked_set_unknown_col`.
- **Fences ignored** (criterion 5): `m = None`. Failed: `test_py_table_rework_fenced`, `test_py_table_rework_tilde`.
- **Any fence closes** (criterion 5): `elif f == fence` → `else`. Failed: the same two tests.
- **First `status=` instead of the last** (criterion 5): Failed: `test_py_table_rework_last`, `test_py_table_rework_not_last`.
- **A box counted outside a Rework section**: Failed: `test_py_table_rework_plain`, `test_py_table_rework_not_last`.
- **First duplicate id wins** (criterion 6): `and not self.found`. Failed: `test_py_dupes_get`, `test_py_dupes_set`, `test_py_dupes_archive_space`.
- **Write via temp file + `os.replace`** (criterion 7, the link is replaced): Failed: `test_py_linked_set`.

Every break ran in the scratch `mutate-ENG-273` (`checkout.sh scratch … mutate-ENG-273 eng-273-port-graph eng-273-port-graph`, created at `67661484…`, since removed). Each was reset with `git checkout -- <file>` (or the added file removed), then `git diff --exit-code`. No provisioning was needed: everything is stdlib Python, there is no lockfile, and `commands.codegen` is empty.

Since then, only `scripts/graph.py` docstrings and one comment changed (`d1fdd6a`). No test file changed, and the listing hash `c404099261eea28a` is the same at both tips.

`tree-record.sh` ran outside the sandbox because inside it the call fails on the sandbox's unreadable dotfile placeholders (`fatal: could not open '.bash_profile'`):
- Before the scratch was created: empty status listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`.
- After the scratch was removed: empty status listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`.
- They match.

## Codegen, build, lint

- codegen: not set.
- build: not set.
- lint (`commands.lint` through `run.sh`): passes. That covers `bash -n` on every script, `py_compile` on bot/scripts/tests, `shellcheck -S warning` (present at `/usr/bin/shellcheck`) over `scripts/*.sh` and `migrations/*.sh`, `test_allow_coverage.py` (20 OK), `test_load_budget.py` (8 OK), and `migration-check.sh`.
- `bash -n` passes on each edited shell caller (`babysit-start.sh`, `checkout.sh`, `rebase.sh`).
- `python3 -m py_compile scripts/graph.py` passes.
- Every acceptance spec I edited was run (above). None is blocked.

## Invariant check

- **Rules agree across agents:** every statement of the graph-script call and the "refuses a `|`" rule in `commands/`, `agents/`, `pipelines/`, `references/`, `templates/` names `graph.py`. `grep -rn graph.sh` there finds nothing (`migrations/` is excluded, frozen). `docs/` and the README never named it.
- **Plugin paths stay portable:** the new prompt calls use `${CLAUDE_PLUGIN_ROOT}/scripts/graph.py`.
- **Merging stays gated:** no gh call added.
- **State upgrades are never skipped:** no REPO.md field, state file format, or layout changed. The template edit is comment text, so there is no migration.
- **No owner answer is lost:** `bot/` untouched.
- `checkout.sh` `read_rows` (critical path): only the interpreter and file name changed. The failure branch still stops the clean before any removal, and the checkout model's `task-bad-graph` state passed in the suite.

## Unverified assumptions added to the ticket

None. No test fakes an external behavior. A related fact about gawk: in a UTF-8 locale it prints `warning: Invalid multibyte data detected` on stderr when `index()` meets invalid bytes inside a cell. That warning would break the model's `stderr: []` for the `sh` impl. So the `linked` state puts the invalid bytes after the row's last `|`, where gawk never calls `index()` on them. A strict decode still fails there, as the breaks showed.

## Defects fixed in code this ticket adds or changes

None found beyond the port itself.

## Out-of-scope findings

1. **`[follow-up ENG-273]` candidate backlog item: awk `-v` escape processing of graph arguments.**
   - Every argument after the command word is escape-processed: `\t` becomes a tab, `\\` one backslash, `\n` a newline, octal and `\x` a byte.
   - A `title=a\nb` passes the newline check, then writes a newline into the cell and splits the row (`scripts/graph.sh` at `c4a1099`, `awk -v args=…`, kept in `graph.py:awk_value`).
   - `set T-1 status=rewor\k` bypasses the rework guard, which compares the raw `rewor\k`, while awk then writes `rework`.
   - The port keeps this, per the ticket. A fix would pass arguments through `ENVIRON` or stdin.
2. **Same follow-up: numeric id comparison.** gawk compares an id cell with no blanks around it, and a `dependsOn` field, numerically against the id. So `get 1` reads a row `|1.0|`, and `archive 1` is refused by a `dependsOn` of `1e0` (`graph.sh` at `c4a1099`, kept in `graph.py:id_matches`/`awk_equal`).
3. **Same follow-up: `add` to a header with no separator line** drops the row and writes an empty line, exit 0 (`graph.sh` END `add` branch, kept in `graph.py:Table.add`).
4. **Same follow-up: other `graph.sh` quirks the `.py` does not reproduce.**
   - gawk 5.2.1's `\u` escape is inconsistent (`A` → `A`, `é` → literal `u00e9`), so `graph.py` treats `\u` as an unknown escape (`u`). Not pinned. The differential check covered no `\u` case after this choice.
   - The awk warnings on stderr are not reproduced either. The model does not pin them (ticket Unverified assumptions).
   - A graph path holding `=` would be read by awk as a variable assignment. `graph.py` reads it as a path.
   - An unreadable graph file exits 2 from awk at the base, and 1 in `graph.py` (Scope: every exit stays 0 or 1).
5. **The design and the ticket disagree on run-pass's callee message.**
   - The M7 design ("Script names in other scripts' output") says run-pass's `<name> exit N` names the `.py` once the callee is ported, in the callee's port PR.
   - The ticket limits `run-pass.py` to its docstring.
   - `scripts/run-pass.py:249` still prints `graph.sh exit N` for a failed `graph.py`, and `test_run_pass.py:test_a_failed_py_callee_is_named_by_its_sh_name` asserts that.
   - I followed the ticket. The manager or the designer should decide.
6. **Environment, not code:** `test_drive_loop…test_driver_env_and_claude_args` and `test_take_request…test_a_leftover_of_a_running_process_is_left_alone` fail in this sandbox at the base too.

## Verdict
verdict: needs_review
tip: d1fdd6a01779080aa85279718567dac09a44c5d2
