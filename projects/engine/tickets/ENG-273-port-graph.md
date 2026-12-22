# ENG-273: Port graph.sh to graph.py with a state machine model

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M7
- **Priority**: high
- **Risk**: high
- **Invariants**: No owner answer is lost; Rules agree across agents; Merging stays gated; Plugin paths stay portable; State upgrades are never skipped
- **Unverified assumptions**: the awk the `sh` impl runs (gawk 5.2.1 here; CI's awk may differ) processes backslash escapes in `-v` values, so an argument holding `\t` or `\\` reaches the table changed; the model pins only those two escapes, since awks differ on how they warn about an unknown escape (stderr); gawk in a UTF-8 locale passes bytes that are not valid UTF-8 through a table unchanged, which the `.py` must match
- **LOC estimate**: 170 (`scripts/graph.py`: the awk program of about 110 lines and the shell around it of about 55, ported; callers' message and call-line edits about 20; tests, the model JSON, and docs excluded)
- **Depends on**: ENG-264, ENG-266, ENG-268
- **On merge**: CONTEXT.md Key surfaces: change `scripts/graph.sh` to `scripts/graph.py` in the TASK-GRAPH.md row schema line
- **Source**: M7.1, M7.2, M7.6; the milestone design's Behavior rules (port of `<name>`), Contracts (Ported script, "Script names in other scripts' output"); plan outline J

## Context

`scripts/graph.sh` reads and edits the TASK-GRAPH.md table by column name (`get`, `set`, `add`, `list`, `archive`, and the `status=rework` guard). It is the only writer of the graph, so its row edits are a key surface, and this ticket ports it under the M7 port recipe: model first, passing on the live `.sh`, then the `.py`, then every caller, then delete the `.sh`. Python callers already go through `script_cmd`, so the shell callers (`babysit-start.sh`, `checkout.sh`, `rebase.sh`), the prompts, the tests, and the messages that name the script change here.

## Scope

**1. Model (first step; passes on the live `.sh` before any `.py` exists).**

- `tests/acceptance/models/graph.json` (model format of ENG-264): `script` `graph`, `origin.path` `scripts/graph.sh`, `origin.commit` the PR base tip (the commit this PR branches from; the reviewer checks it), `kind` `one-shot`, `exits` `[0, 1]` (the header documents no other code).
- `tests/acceptance/test_graph_model.py`: a `ModelCase` subclass with one `state_*`, `is_*`, and `input_*` method per id. State and input ids and how the argument space is split are the implementer's. The model is total, and it must contain a state or input for each of these cases, because each is a branch of the awk program or of the shell around it:
  - the graph file is missing; the file has no `| id |` header; the table has rows;
  - a row whose cell count differs from the header's (an unescaped `|`), which fails every command that parses the table, naming the line;
  - a row with an escaped `\|` cell, which `get` and `list` print as `|` and `set` keeps;
  - duplicate ids (the last row wins for `get`, `set`, and `archive`); a missing id;
  - a graph with extra table-like lines after the first table (only the first table's header counts);
  - `add` to a table with rows and to one with none (the row lands after the last row, else right after the separator);
  - `set` and `add` with an unknown column, with an argument that is not `col=value`, and with a value holding `|` or a newline (checked for every argument of every command, before the command word is judged, and after the file-exists check);
  - `set status=rework` with the ticket file missing, with no `ticket` cell, with no history section, with a `## Rework N` section whose items are all ticked, with an unticked item, with a `## Re-spec N` section, and with the section heading or box only inside a code fence (a fence opened by backticks or tildes; a closing fence of the other kind does not close it); `status=rework` is judged by the last `status=` argument; a row that does not exist makes the guard fail with the `get` error text;
  - `archive` of a row nothing depends on (ARCHIVE.md created with the header copied from the graph, then only the row appended) and again to an existing ARCHIVE.md; `archive` refused while a live row depends on the id (a row whose status is `integrated`, `superseded`, or `discarded` does not count, and `dependsOn` is split on spaces and commas); `archive` on a table without a `dependsOn` column;
  - `list` with no columns, with columns, and with an unknown column; the usage error for each command given the wrong number of arguments; an unknown command; fewer than two arguments (bash's unset-variable death at the base: the model pins exit 1 and a non-empty stderr, not bash's text, which the `.py` cannot share);
  - an argument holding `\t` or `\\` (awk's `-v` turns them into a tab and one backslash before the program sees them): the `.py` reproduces the result. This is a base quirk and the port keeps it. The implementer's report names it as a candidate `[follow-up ENG-273]` backlog item; no script or test fixes it here.
- Messages that named the script: graph.sh's own messages never name the script (`usage: get <id>`, `no row: <id>`, `unknown command: <x>`), so no `{script}` pattern is needed.

**2. `scripts/graph.py`.** `#!/usr/bin/env python3`, stdlib only. The module docstring is graph.sh's header with each `graph.sh` changed to `graph.py`. Arguments, stdout and stderr lines, exit codes, and the files read and written are unchanged. Notes from the base:

- The `.sh` runs `bash "$0" <file> get <id>` to read a row's `ticket` cell for the rework guard; the `.py` reads the row directly and does not start a subprocess. Cell parsing trims spaces and tabs only (not other whitespace), and splits on `|` after protecting `\|`, as the awk `cells` function does.
- Reading and writing the file keeps bytes the command does not touch unchanged, including bytes that are not valid UTF-8 and a last line with no newline; a write goes into the existing file (a symlinked TASK-GRAPH.md stays a symlink and its target changes), as `cat "$tmp" > "$file"` does. A failed command leaves the graph file unchanged.
- `archive` writes ARCHIVE.md beside the graph: when absent it starts with the fixed header text and the graph's table header and separator lines, then the row is appended. The graph file is rewritten only after the checks pass, as at the base.
- Every exit stays 0 or 1.

**3. Callers (the port recipe, step 3).**

- Shell callers (the call line changes to `python3 "$here/graph.py"` or `python3 "$scripts/graph.py"`, as the file's own variable has it): `scripts/babysit-start.sh` (the `list branch pr` call and its `graph.sh list:` failure text), `scripts/checkout.sh` (the `list branch status` call in the clean path that reads `projects/*/TASK-GRAPH.md` and `ARCHIVE.md`), `scripts/rebase.sh` (the `list branch status` call and its `graph.sh list:` failure text). Each of the three is ported later and replaces its file whole; this ticket edits only these lines and the comments that name graph. In `checkout.sh` the call sits in `read_rows`: only the interpreter and file name change, and the existing `|| die 1 "cannot read rows of ..."` branch stays, so a graph that cannot be read still stops the clean before it removes anything.
- Python callers need no call edit (they use `script_cmd`). Messages and comments that name the script change to `graph.py`, in these callers: `scripts/gate.py` (`graph.sh set %s failed` and the docstring), `scripts/rebases.py` (the same message and the docstring), `scripts/reconcile.py` (messages and the docstring), `scripts/refresh.py` (`graph.sh list:`), `scripts/rework.py` (`graph.sh set` messages and docstring), `scripts/control.py` (`Failed("graph.sh", ...)`), `scripts/driver-handoff.py` (message, docstring, and the `GRAPH_SH` name), `scripts/run-pass.py` (docstring), `scripts/runlog.py` and `scripts/automerge.py` (comments), `scripts/merge.sh` (two header comments), and every other script docstring or comment found by searching `scripts/`, `bot/`, and `hooks/` for the old name. The implementer adds `graph.py` to a message's text only where the callee's name appears; an exit-status check stays as it is.
- Parsers of such a line (design: "Script names in other scripts' output"): the base search found no code that reads a line naming `graph.sh`. The implementer repeats the search over `scripts/`, `bot/`, `hooks/`, and `tests/`; any reader of such a line it finds accepts both the `graph.sh` and `graph.py` forms.
- Prompt call lines: `commands/manage.md` Graph section (its call shape line becomes `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/graph.py" ...`, keeping the Plugin script calls shape, and its two other `graph.sh` mentions), `agents/tech-lead.md` (the `get <id>` call in the GitHub-issue step), `pipelines/debug.md` (the `add` line), `references/manage/rework.md` (two mentions). `pipelines/docs.md`, `pipelines/milestone.md`, and `pipelines/standalone.md` say "the graph script" without a name: unchanged.
- `commands/upgrade.md` allow-rule check list: it holds no graph line, so nothing changes there (the allow table, `scripts/allow.sh`, is the allow-port ticket's).
- `templates/TASK-GRAPH.md` header text names `graph.sh` twice; the wording changes to `graph.py`. This is comment text, not a format change, so no migration and no `stateVersion` bump. A repo's existing TASK-GRAPH.md keeps its old text.
- Check lists in tests that name the script: `tests/acceptance/test_graph.py` runs `scripts/graph.py` and keeps its assertions. Every other test that runs the script through `Scratch.run("scripts/graph.sh", ...)`, including a model test another port ticket added that builds graph rows (for example a checkout model test), switches to `scripts/graph.py`, and the same for the helper in `tests/acceptance/fixture.py` (`add_row`). Examples (a sibling ticket may add more): `test_fixture.py`, `test_checkout.py`, `test_gate.py`, `test_gate_skip.py`, `test_next.py`, `test_rebases.py`, `test_reconcile.py`, `test_rework.py`, `test_run_pass.py`, `test_runlog.py`.
- Tests that stub the script (examples: `test_run_pass.py` `test_bounce_sets_row_once`, `test_graph_failure`, and the `logging_plugin` helper, which wrap the real graph through `fake_plugin("graph.sh", ...)`; `test_reconcile.py`'s `bash` PATH shim that fails `T-2`'s set by matching `graph.sh` in argv): once `graph.py` exists in the plugin copy `script_cmd` picks it, so a `graph.sh` stub there is never run, and reconcile's call no longer goes through `bash` on `PATH`. Each such test gets a stub or failure injection that the `.py` path actually reaches and keeps its assertions, except message text that names the script (`test_reconcile.py` asserts `graph.sh set T-2` in stderr: now `graph.py set T-2`).
- `tests/acceptance/test_task_clones_migration.py`: rules at an old path for `graph.sh` stay as input data (migration 005's regex reads rules old repos hold), but assertions on the rules the live `allow` writes for `graph.sh` (the `assertIn(self.rule("graph.sh"), allow)` check) cannot hold once the file is gone; they assert the rule for whichever file exists. A search of `test_allow.py`, `test_allow_coverage.py`, and `test_load_budget.py` found no graph-specific case.
- Delete `scripts/graph.sh`. The `.py` file is plain (the exec bit is not needed).

**Out of scope:** `migrations/*.sh` and `migrations/*.md` (frozen); the `allow` table (the allow port emits both forms); `scripts/ticket-lint.py`, `scripts/state.py`, and `scripts/mdtable.py` (they read TASK-GRAPH.md themselves, not through the script); fixing the awk `-v` escape quirk or any other behavior the model exposes (it goes to BACKLOG.md by the report); the ports of `babysit-start`, `checkout`, and `rebase`; the drive loop's literal-path check list (`graph` is reached through the resolver, not by literal path).

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `test_graph_model.py` passes for the `sh` impl on the live `graph.sh` before the `.py` is added, and for both impls once the `.py` exists. The model is total (the checker rejects an uncovered or doubly covered (state, input) pair) and contains a state or input for every case in Scope item 1's list.
- [ ] The model's `origin.commit` is the commit the PR branches from, and `origin.path` is `scripts/graph.sh`; the `sh` impl tests extract that file from history (they do not use the deleted file).
- [ ] For an argument holding `\t` or `\\`, the `.py` writes the same cell text as the `sh` impl (a tab and one backslash). A reimplementation that stores the argument as typed fails the model test.
- [ ] On a graph file holding bytes that are not valid UTF-8 in an untouched row and no trailing newline, a `set` of another row leaves those bytes unchanged in the `.py`'s output, as at the base. A read that decodes strictly fails.
- [ ] `set status=rework` is refused or allowed per the history-section rule in every case of Scope item 1 (all-ticked, unticked, re-spec, fenced heading), judged by the last `status=` argument, and a missing id fails with the `get` error text. A test fails if the guard reads a heading or box inside a code fence, or the first `status=` instead of the last.
- [ ] A `set` of a row on a graph with duplicate ids changes the last row of that id, and `get` reads it; a test fails if the first is used.
- [ ] A symlinked TASK-GRAPH.md is edited through the link (the link remains and its target changes); a failed command leaves the file byte-identical.
- [ ] The messages of the callers in Scope item 3 name `graph.py`, and a `get`/`set`/`list` failure through each Python caller still stops it with the same exit status as at the base (existing tests of `gate`, `reconcile`, `rework`, `refresh`, `rebases`, `driver-handoff`, `control`, `run-pass` pass with their assertions, apart from message text and stubs named in Scope item 3).
- [ ] `babysit-start`, `checkout clean`, and `rebase` (shell callers, still `.sh`) run the `.py` through `python3` and behave as at the base on a graph with rows, and on a graph the script cannot read: each exits as at the base with a message that names `graph.py`; `checkout clean` with a graph it cannot read exits 1 with `cannot read rows` and removes no checkout. The existing tests of these three pass.
- [ ] After the `.sh` is deleted, every existing test that runs the graph through the fixture helper, including `fixture.add_row`, passes unchanged apart from the path, and `test_graph.py` keeps every assertion.
- [ ] No prompt, command, pipeline, reference, agent, template, or `docs/` page names `graph.sh` as the script to call or run; the `commands/manage.md` Graph section's call line is a `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/graph.py"` call in the Plugin script calls shape, and every other statement of the rule, "graph.sh refuses a `|`", reads `graph.py`. (review-checked text, scoped to `commands/`, `agents/`, `pipelines/`, `references/`, `templates/`, `docs/`, and the README; `migrations/` is excluded)
- [ ] Every script docstring and comment that named `graph.sh` as the callee names `graph.py`, and the `.py`'s docstring equals the old header with only the script name changed. (review-checked text)
- [ ] `test_allow_coverage.py`, `test_load_budget.py`, the full acceptance suite (`scripts/test-parallel.sh`), and `python3 -m py_compile scripts/graph.py` pass; `bash -n` and `shellcheck -S warning` pass on each edited shell caller.
- [ ] No INVARIANTS.md regressions

## Open questions

none
