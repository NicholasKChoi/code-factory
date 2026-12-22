# ENG-273 review 4

- Branch `eng-273-port-graph`, tip `d1fdd6a01779080aa85279718567dac09a44c5d2`.
- Base `origin/main` at `c4a1099df1b306d8d2d0c2dd2762187f0e46f759`, which is also the merge base.
- First review of the ticket: there is no earlier review or acceptance-test report, so this was a full review, not a delta.
- Scratch: `review-eng-273-port-graph`.

## Blocking findings

- scripts/run-pass.py:249 - contract - The design and the ticket disagree on how run-pass names a failed graph call.
  - What the code does: `Driver.script` still reports a failed `graph` call as `graph.sh exit N` (`what=f"{name}.sh"`). The handoff line becomes `read failed: graph.sh exit 3: boom` even though `scripts/graph.sh` no longer exists.
  - What the design says: `design/M7.md` "Script names in other scripts' output" is an owner decision of 2026-12-21. It says run-pass's `<name> exit N` "names the `.py` once that callee is ported, in the callee's port PR". ENG-265 repeats this: "Each callee's own port changes its names". This PR is graph's port PR.
  - What the ticket says: Scope item 3 limits `run-pass.py` to its docstring.
  - Test conflict: the existing test `test_run_pass.py:test_a_failed_py_callee_is_named_by_its_sh_name` (an ENG-265 criterion) asserts `graph.sh exit 3` for a stub `graph.py`. That criterion says "A `Driver.script` that ... builds it from the resolved file fails".
  - The implementer followed the ticket and raised this as out-of-scope finding 5.
  - Why it matters: the owner-facing handoff and log text names a script that is gone, against a recorded owner decision.
  - Direction: the spec decides (see Spec gaps).

## Acceptance criteria

1. **pass.** The model test passes on the `sh` impl on the live `graph.sh` before the `.py`, then on both impls.
   - Evidence: the implementer's record (242, then 484 tests), and the commit order. `4028660` adds the model with no `graph.py`; `df277c6` adds the `.py`.
   - Totality is enforced by `modelcheck._check_total` and `_check_reachable` at class creation.
   - Every case in Scope item 1 has a state or input. I checked each one against `graph.json` and `test_graph_model.py`:
     - missing file, `headerless`, `table`, `bad-row` (line 8);
     - the `\|` cell (T-1 `a \| b`: `get` and `list` show `a | b`, and `table-set` keeps `\|`);
     - `dupes`, the `*-missing` inputs, `two-tables`, `table-add` and `empty-add`;
     - unknown column, not `col=value`, `|`, and newline for `set` and `add`;
     - value checked before the command (`pipe-first`) and after the file check (`missing-file` carries `a|b`);
     - every rework case: `no-file`, `no-cell`, `plain`, `ticked`, `open`, `respec`, `fenced`, `tilde`, `last`, `not-last`, `missing`;
     - archive: free (retired dependents T-4, T-7, T-8), `archived-twice`, space and comma refusals, `no-depends`;
     - list: none, columns, unknown; the four usage errors, the unknown command, `too-few`;
     - the `\t` and `\\` argument (`set`).
2. **pass.** The model has `origin.path` `scripts/graph.sh` and `origin.commit` `c4a1099…`, which equals `git merge-base origin/main HEAD`.
   - With the live file gone, `ModelCase._sh_path` takes `Scratch.old_scripts(origin_commit)`.
   - `test_the_live_graph_sh_is_gone` pins the deletion.
   - CI checks out with `fetch-depth: 0`, so the commit is reachable there.
3. **pass.** `set` writes the cell `a<TAB>b\c` (the `table-set`, `dupes-set`, and `linked-set` worlds), and the `sh` impl agrees. The implementer's break that stores values as typed failed three `py` tests.
4. **pass.** The `linked` world has `\xff\xfe` after T-2's last `|` and no trailing newline. `set T-1` keeps those bytes and adds the newline, as the base does. The implementer's strict-decode break failed three tests.
5. **pass.** The model covers all-ticked, unticked, re-spec, a fenced heading or box (fences of both kinds), the last `status=` in both orders, and a missing id giving `no row: T-9`. The implementer's fence and first-`status=` breaks failed the named tests.
6. **pass.** `dupes-get` reads the second row's title, and `dupes-set` changes the second row. The implementer's first-match break failed them.
7. **pass.**
   - `linked-set` asserts that the link stays, with the same target, and that the target's bytes change.
   - Every `=` transition compares both files byte for byte.
   - The implementer's temp-file-plus-`os.replace` break failed.
8. **pass by reading.** Every Python caller in Scope item 3 names `graph.py` (diff above), and exit statuses are unchanged (only message text changed).
   - `test_reconcile`'s injected failure now goes through a plugin-copy `graph.py` that the `.py` path reaches.
   - The implementer's full-suite run shows the existing tests passing.
   - The one exception is the run-pass callee message (Blocking finding).
9. **pass by reading.**
   - Each of `babysit-start.sh:103`, `checkout.sh:784`, and `rebase.sh:325` runs `python3 "$here|$scripts/graph.py"`.
   - The failure branches are unchanged apart from the name (`fail "graph.py list: …"`, `die 1 "cannot read rows of $f"`, `stop failed 1 0 "graph.py list: …"`).
   - The checkout model's `task-bad-graph-on-clean` still pins `cannot read rows`, exit 1, and state `=`.
   - `test_rebase:514` pins `graph.py list:`.
   - No existing test covers babysit-start with an unreadable graph (see notes).
10. **pass.** Only the path changed in `fixture.add_row` and in each listed test. `test_graph.py` changed only in `run_graph`'s path.
11. **pass.**
    - `git grep graph.sh` over `commands/`, `agents/`, `pipelines/`, `references/`, `templates/`, `docs/`, and README finds nothing.
    - The manage.md Graph call line is `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/graph.py" "$PROJECT_DIR/TASK-GRAPH.md" <subcommand> ...`, which is the Plugin script calls shape.
    - The "refuses a `|`" statements in manage.md:401, rework.md:18, and the template all read `graph.py`.
12. **pass.**
    - No script docstring or comment in `scripts/`, `bot/`, or `hooks/` still names `graph.sh`.
    - The `graph.py` docstring equals the old header with the name substituted. I diffed them: identical.
13. **pass.**
    - `commands.lint` passes in the scratch. That covers `bash -n`, `py_compile`, `shellcheck -S warning` (present), `test_allow_coverage` (20 OK), `test_load_budget` (8 OK), and `migration-check.sh`.
    - The full suite is the implementer's record: 100/103 modules, with `test_rebase` fixed afterwards. The other two failures are reproduced at the base.
14. **pass.** No INVARIANTS.md regressions (below).

## Invariants touched

- **Rules agree across agents: holds.** Every statement of the graph-script call and of the `|` rule names `graph.py`. `pipelines/docs.md`, `milestone.md`, and `standalone.md` say "the graph script".
- **State upgrades are never skipped: holds.** `templates/TASK-GRAPH.md` changed only comment text. No field, format, or layout changed, so no migration is needed.
- **Merging stays gated: holds.** No `gh` call was added.
- **Plugin paths stay portable: holds.** The new prompt calls use `${CLAUDE_PLUGIN_ROOT}/scripts/graph.py`.
- **No owner answer is lost: holds.** `bot/` is untouched.
- **Critical path `checkout.sh` `read_rows`: holds.** Only the interpreter and file name changed. A missing `python3` (127) or a failed read still reaches `die 1` before any removal.

## Correctness

I ported line by line against the base `graph.sh` and its awk program:
- the order of checks (file, value, command, rework guard, columns);
- the `-v` escape handling for the id and for the values, including a `\037` that makes an extra split;
- the raw `status=` the guard compares;
- the guard's error texts using the raw id;
- `cells`, `trim`, `shown`, render, `add` placement (including a header with no separator);
- `archive`'s retired-status skip and its `[ ,]+` split, which matches awk's leading-empty-field behaviour;
- the header copy, and writing ARCHIVE.md before the graph.

Differential probe: I ran the base `graph.sh` and this `graph.py` over 10 extra worlds × 23 argvs, 230 cases. All matched on exit, stdout, stderr (with awk's own `awk:` warnings filtered), graph bytes, and ARCHIVE.md bytes. The cases included:
- a CRLF file, trailing blanks after the last `|`, and a header with no closing `|`;
- numeric ids (`|1.0|`, `+nan`), an empty id, a tab-padded id, and a `\\|` cell;
- a ticket with an indented fence;
- the escapes `\q`, a trailing `\`, `\x`, `\x4g`, `\400`, `\8`, and `\037`;
- `=x`, `a=b`, an empty value, `add id= id=T-9`, `archive 1` against a `dependsOn` of `1`, and `list ""`.

## Linter

`commands.lint` exit 0. No issues.

## Review bot

No `reviewBot` block in REPO.md, so this section was skipped.

## Bot reconciliation

None (no bot).

## Mutation record

- `mutation-items.sh check … origin/main ENG-273-implementer-3.md` exit 0. The only output was sandbox placeholder skips and `graph.json: unrecognized test file kind`.
- The listing has 5 items. Each has an item row with a real failing line, and the hash `c404099261eea28a` is current.
- The one added test has its claim row (`claim tests/acceptance/test_graph_model.py:366`), and its failing line 367 is the assertion that checks the claim.
- Each failing line I read is the item's own assertion. Since the record only docstrings changed (`d1fdd6a`), not the tested code paths.

## Pre-existing tests edited

Each edit is covered by a rule:
- **Path swaps:** Scope item 3, check lists.
- **`test_run_pass` stubs and `test_reconcile`'s plugin-copy failure:** Scope item 3, "Tests that stub the script". The assertions are unchanged except the `graph.py set T-2` message text the ticket names.
- **`test_rebase:514`:** criterion 9 requires the message to name `graph.py`.
- **`test_task_clones_migration:733`:** Scope item 3, which asks for the rule of whichever file exists.

## Non-blocking notes

- `scripts/reconcile.py:341`: the helper is still named `graph_sh` although it runs whichever graph script exists. `test_plugin_callers.py:229` calls it by that name. A rename belongs with the reconcile or wrapper cleanup.
- `scripts/babysit-start.sh:103-104`: no existing test runs babysit-start on a graph it cannot read. Criterion 9 passes by reading (`fail` exits 1, the same as the base). Acceptance-test may add coverage.
- `tests/acceptance/test_task_clones_migration.py:733`: the `graph.sh` branch of the conditional is dead once this merges. The ticket asks for this form.
- `tests/acceptance/models/graph.json` is not in `mutation-items.sh`'s listing ("unrecognized test file kind").
  - Each transition pins the exit, both streams, and the whole-file bytes, and passed on the base `graph.sh`. So no transition is a restated literal.
  - A model-aware listing would let review check transitions as items. This belongs to the model harness's ticket, not this one.
- The base quirks kept by design: the awk `-v` escapes (`\n` in a value splits a row; `status=rewor\k` gets past the guard), numeric id comparison, and `add` to a header with no separator. The implementer's report lists them as `[follow-up ENG-273]` backlog candidates, as the ticket asks.
- `agents/tech-lead.md:197-198`: the `get` call leaves `${CLAUDE_PLUGIN_ROOT}/…` unquoted, as the base did. The Plugin script calls shape quotes it.

## Coverage

- **Files reviewed:** all 38 changed files, plus the base `scripts/graph.sh`, `tests/acceptance/modelcheck.py`, `scripts/plugin.py` (`script_cmd`), the `run-pass.py` `Driver.script`, sibling `test_checkout_model.py`, design `M7.md` (script-name contract), and ENG-265 for the run-pass naming criterion.
- **Not run:** acceptance and model tests, which review does not run. Coverage was judged by reading and from the implementer's record.
- **UI inspection:** not run, because `commands.preview` is empty and there is no browser UI.
- **REPO.md Review checklist:**
  - Every diff: no REPO.md field or format change; plugin paths fine; rules agree.
  - Engine prompts: each changed call is run by the same agent as before, with the same inputs.
  - Scripts: the shell callers' usage headers match; no destructive step changed; `read_rows` still fails closed.
  - Bot and Hook: not touched.

## Spec gaps

- Run-pass's callee message for a failed `graph` call (`scripts/run-pass.py:249`, `what=f"{name}.sh"`). The M7 design's owner decision "Script names in other scripts' output" says this graph port PR makes it name `graph.py`. The ticket limits `run-pass.py` to its docstring, and ENG-265's criterion behind `test_run_pass.py:test_a_failed_py_callee_is_named_by_its_sh_name` pins `graph.sh exit N` for a stub `graph.py`. The ticket must choose one, either:
  - (a) in this ticket, run-pass names graph `graph.py exit N`. The ticket then also says how: explicit per-callee text, or the resolved file's name while no `.sh` exists. It also says the `graph` row of that test changes to `graph.py exit 3` under the stub rule, while the `code-repo` row keeps `.sh`;
  - (b) the change is deferred to a named later ticket, with the design updated to say so.

  [mechanical]

## Verdict
verdict: NEEDS_SPEC
tip: d1fdd6a01779080aa85279718567dac09a44c5d2
