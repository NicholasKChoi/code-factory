# ENG-246: Add scripts/state.py, one reader of the graph, checkpoint, and run logs

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M6
- **Priority**: high
- **Risk**: standard
- **Invariants**: No owner answer is lost (this ticket edits nothing under `bot/`; it only keeps script names from shadowing its modules); Merging stays gated (`refresh.py` and `next.py` are under `scripts/**`; neither gains a path that opens, un-drafts, or merges a PR)
- **Unverified assumptions**: `os.replace` of a temp file in the same directory replaces the target atomically on the filesystems the state dir lives on (POSIX); tests run on a temp dir and can only show the final content, not atomicity under a crash
- **LOC estimate**: 130 (new `scripts/state.py` ~90, the `next.py` and `refresh.py` call-site switches ~30, 7 rules in `scripts/allow.sh`; business logic only, tests excluded)
- **Depends on**: none
- **On merge**: none
- **Source**: `design/M6.md` Modules and Contracts (`scripts/state.py`), `plans/M6.md` outline A; M6.2, M6.5

## Context

The graph table, `checkpoint.json`, and the run logs are read by hand in `scripts/next.py` and `scripts/refresh.py`, each with its own head rule and its own checkpoint write; every M6 script would add a third copy. This ticket adds one import-only module for them and the seven base-group allow rules the later M6 scripts need, so those tickets never conflict in `scripts/allow.sh`. No visible behavior of `next.py` or `refresh.py` changes.

## Scope

New `scripts/state.py`: import-only (never run as a command), stdlib only, module docstring states the contract in the shape of `scripts/declines.py`. Imports `mdtable` and `declines` the way `next.py` does (script directory on `sys.path`). Contract, per `design/M6.md`:

- `graph(project) -> (cols, rows)`: reads `<project>/TASK-GRAPH.md` through `mdtable.rows(strict=True)` with `where` naming the file. `cols` is the header of the first table whose first cell is `id`. `rows` follow the rule `next.py` `graph_rows` applies today (`mdtable.rows(text, {"id"}, ...)` filtered to a non-empty `id` and `list(r) == cols`): dicts keyed by column, one per row with a non-empty `id`, from every table whose header equals `cols` (same columns, same order); rows of a table that has an `id` column but a different header are dropped. Not `first=True`: that would drop a later table with the same header and stop raising on a malformed row in a later table. A missing file gives `([], [])`. A malformed row (cell count differs from its header) in any table with an `id` column raises `mdtable.TableError` unchanged, also when that table's header differs from `cols`.
- `deps(row) -> [id]`: `dependsOn` split on `[\s,]+`, empty cells dropped; a row with no `dependsOn` column gives `[]`.
- `checkpoint(project) -> dict`: `<project>/checkpoint.json`; a missing file reads as `{"openPRs": {}}`; malformed JSON, or JSON that is not an object, raises `StateError` (today `refresh.py` `read_checkpoint` and `next.py` `read_state` both reject a non-object).
- `recorded_head(cp, pr) -> str | None`: `openPRs.<pr>.headSha` when it is a string matching `declines.HEX`, else `None`; an absent or wrong-typed `openPRs` or entry gives `None` (the `next.py` `recorded_head` rule).
- `update_checkpoint(project, fn)`: reads like `checkpoint`, applies `fn(dict)`, writes through a temp file in the same directory and `os.replace`, keeping the target's file mode (`0o644` for a new file) and removing its temp file when the write fails (the `refresh.py` `write_head` rule). A missing file starts from `{"openPRs": {}}`. A stale temp from a crashed write never blocks or leaks into the next write.
- `run_logs(project) -> [path]`: `<project>/reports/run-*.md` sorted by name; none gives `[]`.
- `StateError(ValueError)`.

Switch the existing readers, no behavior change:

- `scripts/next.py`: `graph_rows`, `recorded_head`, and the checkpoint read in `read_state` use `state`. A missing or malformed-JSON checkpoint still reads as `{}` (catch `StateError` for malformed JSON); a checkpoint that is JSON but not an object still raises `Failure("checkpoint.json is not a JSON object")`, so the two cases must be told apart (the `StateError` message or a subclass, implementer's choice). `merge_candidates` and `read_graph` keep their results for the same inputs. Keep `next.py`'s other behavior, including a `TableError` becoming `graph_error`.
- `scripts/refresh.py`: `read_checkpoint` keeps its failure messages (unreadable, not an object, `openPRs` not an object, entry not an object) as `Failed`; `recorded_head` and `write_head` come from `state` (`write_head` becomes an `update_checkpoint` call that sets `openPRs.<pr>.headSha`). A `StateError` or `OSError` at the write maps to the same `Failed` outputs as today ("did not record it", "could not record head"). `refresh.py` keeps its own `graph_row` (it reads the graph through `graph.sh`, which is not part of this ticket).
- Every other reader of the pattern, as a rule: `scripts/control.py` `graph_rows`, `scripts/driver-handoff.py`, `scripts/babysit-start.sh`, `scripts/merge.sh`, and `scripts/retro-gather.sh` read the same files but are out of scope.

`scripts/allow.sh`: add to the base-group `rules=(...)` array, next to the other `python3` rules, `Bash(python3 $scripts/<name> *)` for `batch.py`, `backlog.py`, `reconcile.py`, `rework.py`, `model.py`, `gate-skip.py`, and `runlog.py`. No rule for `automerge.py` (it runs only through `merge.sh`). No new M6 script name (these seven, `automerge.py`, and `state.py`) may equal a module name in `bot/` (today `board`, `discord_transport`, `fake`, `intake`, `run`, `slash`, `sync`), because `bot/board.py` puts `scripts/` first on `sys.path` and a same-named script would shadow the bot module; that is why the backlog matcher is `backlog.py`, not `intake.py`. Update the header comment of `allow.sh` only if it enumerates the base-group scripts (it states the base group generally; the search found no list to fix). The scripts themselves do not exist yet, so `test_allow_coverage.py` sees no prompt call to them; this ticket adds no prompt call.

Tests, in new file `tests/acceptance/test_state.py` on `ScratchCase` (exemplar `tests/acceptance/test_lock.py`) importing the module the way `test_next.py` or `test_mdtable.py` imports a script module, and in `tests/acceptance/test_allow.py` beside `RunPassAllowTest`. Existing tests that pin what the switch touches (examples: `tests/acceptance/test_next.py` rows on checkpoint and graph reads, the `merge.sh refresh` cases in `tests/acceptance/test_merge.py`) keep their assertions; none is expected to change. No migration and no `stateVersion` bump: no state file format, REPO.md field, or state dir layout changes.

**Out of scope:** the other M6 scripts and their allow-covered prompt calls; `rebase.sh --caller`; moving `control.py`, `driver-handoff.py`, or any shell reader to `state.py`; any `commands/manage.md` change; `MANAGE_LIMIT`.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] (respec 2) `state.graph` returns the header of the first table of `TASK-GRAPH.md` whose first cell is `id` and dict rows from every table with that same header; a row with an empty id is dropped, rows of a later table that has an `id` column but a different header are not returned, rows of a later table with the same header are returned, a row whose cell count differs from its header raises `mdtable.TableError` naming the file in any table with an `id` column (including one whose header differs from the first), and a missing file returns no columns and no rows. A test fails if the different-header table's rows are merged in, if the same-header table's rows are dropped, or if a malformed row in either table is skipped.
- [ ] `state.deps` splits `dependsOn` on commas and whitespace together (`ENG-1,ENG-2 ENG-3` gives three ids), drops empty cells (an empty cell and a trailing comma give no empty id), and gives an empty list for a row with no `dependsOn` column.
- [ ] `state.checkpoint` returns `{"openPRs": {}}` for a missing file, the parsed object for a valid one, and raises `StateError` for malformed JSON and for a JSON array or scalar; a test fails if a malformed file reads as empty.
- [ ] `state.recorded_head` returns the head only for a string matching `declines.HEX` (a 7-digit and a 40-digit lowercase hex are accepted); it returns `None` for an uppercase or non-hex string, a non-string, a missing entry, a missing `headSha`, and a wrong-typed `openPRs` or entry.
- [ ] `state.update_checkpoint` writes the change and keeps every unrelated key; creates the file with `openPRs` plus the change when it is missing; replaces the file even when a stale temp file from an earlier crash sits in the directory; keeps the target's file mode; leaves the target unchanged and no temp file behind when `fn` raises or the existing file is malformed (raising `StateError`).
- [ ] `state.run_logs` lists only `reports/run-*.md`, sorted by name (a name that sorts before another by timestamp comes first even when created later), and returns `[]` when `reports/` is absent or holds none.
- [ ] `next.py` output is unchanged for a missing checkpoint (reads as empty), a malformed-JSON checkpoint (reads as empty, no failure), and a graph with a malformed row (`graph_error`, as today); a checkpoint that is JSON but not an object still fails with `checkpoint.json is not a JSON object`. The existing `next` acceptance cases pass without an edited assertion.
- [ ] `merge.sh refresh` behaves as before: a recorded head is written through the shared writer with `rerunTally` and other keys kept, an unreadable or non-object checkpoint and a wrong-typed `openPRs` or entry still print `failed` before any `gh` call, and a checkpoint that cannot be written after the push still prints `failed` naming the new head. The existing `merge.sh refresh` cases in `test_merge.py` pass without an edited assertion.
- [ ] `allow.sh --print` (no flags) lists exactly one `Bash(python3 <scripts dir>/<name> *)` rule for each of `batch.py`, `backlog.py`, `reconcile.py`, `rework.py`, `model.py`, `gate-skip.py`, and `runlog.py`, and none for `automerge.py` or `intake.py`; a plain `allow.sh` run adds them too. `test_allow.py` and `test_allow_coverage.py` pass.
- [ ] (respec 1) No script basename in the `allow.sh --print` python3 rules, and no `scripts/state.py` or `scripts/automerge.py`, equals a `bot/*.py` module name; a test lists `bot/*.py` at run time and fails on a collision, so a rule for `intake.py` fails it.
- [ ] (rework 1) `merge.sh refresh` with a checkpoint that is not valid JSON prints `failed` with `checkpoint.json unreadable: <the JSON parser's message>`, naming `checkpoint.json` once, as at the base.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-12-19

- Design change: the intake script is renamed `backlog.py` because `scripts/intake.py` would shadow `bot/intake.py`.
- Changed: the allow rule and criterion name `backlog.py`; added the no-collision rule and criterion.
- Existing branch work: none yet.

## Re-spec 2 - 2026-12-20

- Underspecified: `graph` said a second id-headed table's rows are dropped, which contradicts today's `next.py` `graph_rows` rule (it keeps every table with the first's header and raises on a malformed row in any table with an `id` column).
- Changed: Scope `graph` states today's rule and rules out `first=True`; criterion 1 drops only a different-header table's rows, keeps a same-header table's, and raises on a malformed row in any `id`-column table.
- Existing branch work: none yet.

## Rework 1 - 2026-12-20 (review)

Source: reports/ENG-246-review-7.md; passed tips: none; bounced tip: 8942d18c47f2e400db6ad2f89a80d225a3e05a59

### Findings
- scripts/refresh.py:66: a non-JSON checkpoint prints `checkpoint.json unreadable: checkpoint.json: <err>`, naming the file twice.
- tests/acceptance/test_allow.py:185: class name carries a milestone id.
- tests/acceptance/test_state.py:63,82,85,158,181: mutation record lacks claim rows for them.

### Required fixes
- [ ] scripts/refresh.py:66 - In `state.checkpoint` (`scripts/state.py:79`), raise `StateError(...) from e`. In `refresh.read_checkpoint`, add `except state.StateError as e: raise Failed("checkpoint.json unreadable: %s" % e.__cause__)` before `except (OSError, ValueError)`, so a malformed-JSON checkpoint prints `checkpoint.json unreadable: <json error>` as at the base, naming the file once.
  criterion: new: `merge.sh refresh` with a checkpoint that is not valid JSON prints `failed` with `checkpoint.json unreadable: <the JSON parser's message>`, naming `checkpoint.json` once, as at the base. (rework 1)
- [ ] tests/acceptance/test_allow.py:185 - Rename `M6ScriptAllowTest` to `PythonScriptAllowTest` (no milestone id in test code).
- [ ] tests/acceptance/test_state.py:63 - In the implementer report's Mutation checks, add one `claim <file:line>` row for each of `test_state.py:63`, `:82`, `:85`, `:158`, and `:181`, each naming the claim in its test name and the failing assertion the recorded break hits (`:64`, `:83`, `:87`, `:162`, `:185`).

## Rework 2 - 2026-12-20 (review)

Source: reports/ENG-246-review-9.md; bounced tip: f4e782e40bdbe8b23935f1c9513279338996d960

### Required fixes

- [ ] tests/acceptance/test_state.py:149 - Rewrite `test_a_stale_temp_does_not_block_or_leak` so the stale temp is left by a crashed `update_checkpoint`, not planted under a fixed name.
  - Step 1: write `checkpoint.json` = `{}`.
  - Step 2: run `subprocess.run([sys.executable, "-c", "import os, sys; sys.path.insert(0, sys.argv[1]); import state; os.replace = lambda *a: os._exit(3); state.update_checkpoint(sys.argv[2], lambda cp: cp.update(crashed=1))", os.path.join(PLUGIN_ROOT, "scripts"), self.project])`.
  - Step 3: assert return code `3`, `len(self.temps()) == 1`, and the target still `{}`.
  - Step 4: call `state.update_checkpoint(self.project, self.setter)` inside `try`, with `except OSError as e: self.fail(...)`.
  - Step 5: assert the target reads `{"openPRs": {"5": {"headSha": "abcdef0"}}}` (it was `{}` before the call).
  - The test must fail when `scripts/state.py:96`'s `mkstemp` is replaced by a fixed `path + ".tmp"` opened with `O_WRONLY | O_CREAT | O_EXCL` (`FileExistsError` hits the `self.fail` line).
  - Record the new test's items and its "does not block" and "does not leak" claim rows in the next implementer report, with the `self.fail` line as the "does not block" failing line.
