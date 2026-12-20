# ENG-246 review 7

- Branch `eng-246-state-py-shared-state-reader`, tip `8942d18c47f2e400db6ad2f89a80d225a3e05a59`, base `origin/main`. Full review (first review of this ticket).
- Diff: `scripts/state.py` (new), `scripts/next.py`, `scripts/refresh.py`, `scripts/allow.sh`, `tests/acceptance/test_state.py` (new), `tests/acceptance/test_allow.py`.

## Blocking findings

1. `scripts/refresh.py:66` (with `scripts/state.py:79`) - correctness - `merge.sh refresh` on a malformed-JSON checkpoint now prints the file name twice. `state.checkpoint` raises `StateError("checkpoint.json: <json error>")`, a `ValueError`, and `read_checkpoint` wraps it again as `"checkpoint.json unreadable: %s"`. Probe (the same `{` checkpoint through both versions of `read_checkpoint`):
   - base: `checkpoint.json unreadable: Expecting property name enclosed in double quotes: line 1 column 2 (char 1)`
   - tip: `checkpoint.json unreadable: checkpoint.json: Expecting property name enclosed in double quotes: line 1 column 2 (char 1)`

   This is the stdout line `refresh: #<pr> failed at <tip>: ...` that the manager reads. A non-UTF-8 file (`UnicodeDecodeError`, also a `ValueError`) shows the same doubling. The ticket says `read_checkpoint` "keeps its failure messages" and that "no visible behavior of ... `refresh.py` changes". `test_merge.py:536` only matches `.*checkpoint.json`, so it does not catch this. Direction: in `state.checkpoint`, raise with `raise StateError("checkpoint.json: %s" % e) from e`. In `refresh.read_checkpoint`, add `except state.StateError as e: raise Failed("checkpoint.json unreadable: %s" % e.__cause__)` after the `NotAnObject` clause and before `except (OSError, ValueError)`. The base text then comes back unchanged.
   criterion: new: `merge.sh refresh` with a checkpoint that is not valid JSON prints `failed` with `checkpoint.json unreadable: <the JSON parser's message>`, naming `checkpoint.json` once, as at the base.
2. `tests/acceptance/test_allow.py:185` - convention - the class name `M6ScriptAllowTest` contains a milestone id. common.md Shipped-artifact hygiene keeps milestone ids out of code and tests, and no other test in `tests/acceptance/` uses one: compare `RunPassAllowTest` (`test_allow.py:170`) and `DriverHandoffAllowTest` (`test_allow.py:177`). Direction: rename it to `PythonScriptAllowTest`, keeping the same line so the record's line numbers still hold.
3. `tests/acceptance/test_state.py:63`, `:82`, `:85`, `:158`, `:181` - test - the mutation record (`ENG-246-implementer-6.md`, Mutation checks) has item rows for these tests but no `claim <file:line>` row for the claim each name makes:
   - `:63` a missing file gives nothing
   - `:82` a missing file reads as empty openPRs
   - `:85` a valid file is returned
   - `:158` the file mode is kept
   - `:181` a failed write removes its temp

   Review requires one claim row per name claim, and a missing one blocks like a missing item row. Direction: add one claim row per test to the next implementer report. The breaks and failing lines already recorded qualify, so no new mutation run is needed:
   - `:63`: missing-file branch dropped, failing at `:64`
   - `:82`: missing returns `{}`, failing at `:83`
   - `:85`: return `{}`, failing at `:87`
   - `:158`: mode forced to `0o644`, failing at `:162`
   - `:181`: `os.unlink(tmp)` removed, failing at `:185`

## Acceptance criteria

1. (respec 2) `state.graph`: **pass**. `state.py:55-64` takes `cols` from the first `id`-headed table, keeps same-header rows with a non-empty id, and uses `mdtable.rows(text, {"id"}, where=path)` (strict by default), so a malformed row raises in any `id`-column table. Tests: `test_state.py:37`, `:44`, `:50` (three subTests, file named), `:63`.
2. `state.deps`: **pass**. Tests at `test_state.py:68`, rows for the mixed separators, an empty cell, a trailing comma, and no column.
3. `state.checkpoint`: **pass**. Tests at `test_state.py:82`, `:85`, `:89` (`{not json`, `""`, `[1]`, `3`, `null`).
4. `state.recorded_head`: **pass**. The table at `test_state.py:107` covers 7 and 40 hex digits, uppercase, non-hex, trailing non-hex, 6 digits, an int, another PR, a missing headSha, an entry string, an `openPRs` list or string, and no `openPRs`.
5. `state.update_checkpoint`: **pass**. Tests at `test_state.py:136`, `:143`, `:149`, `:158`, `:164`, `:181`. Code: the read and `fn` run before `mkstemp`, and `except BaseException` unlinks the temp.
6. `state.run_logs`: **pass**. `test_state.py:189` (files created in reverse name order, `[]` before `reports/` exists). The "reports/ holds none" case is not tested on its own, but the glob plainly gives `[]` there (read from code).
7. `next.py` unchanged: **pass**, by reading the code. A missing checkpoint now reads as `{"openPRs": {}}` instead of `{}`, but `open_prs` is only tested for truthiness (`next.py:408`) and `recorded_head` gives `None` either way. Malformed JSON hits `StateError`, which gives `{}`. `NotAnObject` becomes `Failure("checkpoint.json is not a JSON object")`. A `TableError` still reaches `graph_error`. No `test_next.py` assertion was edited.
8. `merge.sh refresh` behaves as before: **fail**, see blocking finding 1 (the malformed-JSON failure message changed). The rest passes by reading the code: the write goes through `update_checkpoint` with `rerunTally` and other keys kept, the shape failures print `failed` before any gh call, and a failed write maps to "did not record it" or "could not record head". No `test_merge.py` assertion was edited.
9. `allow.sh --print` rules: **pass**. Seven rules added at `allow.sh:88-94`. Tests at `test_allow.py:194` and `:202`. `commands.lint` (which includes `test_allow_coverage.py`) passes.
10. (respec 1) No bot-module collision: **pass**. `test_allow.py:207` lists `bot/*.py` at run time, asserts `intake.py` is present, and intersects that set with the rule names plus `state.py` and `automerge.py`.
11. No INVARIANTS.md regressions: **pass** (below).

## Invariants touched

- Merging stays gated (`scripts/**`): **holds**. The diff adds no `gh pr create/ready/merge`, and `refresh.py`'s gh calls are unchanged.
- No owner answer is lost (`bot/**` is untouched; name shadowing could still affect it): **holds**. No new script name equals a `bot/*.py` module, and no module under `bot/` or `scripts/` imports a top-level `state` that `scripts/state.py` could shadow.
- State upgrades are never skipped: **holds**. `scripts/state.py` does not match `scripts/*state*.sh`, and no state format, field, or layout changes.
- Rules agree across agents, and Plugin paths stay portable: not touched (no prompt file changed).

## Spec checklist

- Contracts: `checkpoint.json` keys (`openPRs`, `headSha`, `rerunTally`) match CONTEXT.md Key surfaces. The `state.py` functions and signatures match `design/M6.md` `scripts/state.py`. The extra `NotAnObject(StateError)` is the subclass the ticket explicitly allowed.
- Scope: no other M6 script, no change to `manage.md`, `control.py`, or `driver-handoff.py`. Out of scope is respected.
- Open questions: none to answer. No invented constants (`0o644` is carried over from the base `write_head`).
- Naming: fine, apart from finding 2.
- Engine invariant items: the gh-pr item holds. The others do not apply to these paths.

## Mutation record

`mutation-items.sh check <task checkout> origin/main ENG-246-implementer-6.md` printed nothing and exited 0, so every item has a row and the hash is current. No earlier acceptance-test report exists, so there is no `--skip-hash` or `--skip-item`. Checked by reading:
- Each failing line is the item's own assertion.
- The rejected alternatives were run as working implementations: `first=True`, the merge of a different header, an mtime sort, and `match` vs `fullmatch`.
- The claim rows are missing only for the five tests in finding 3.

## Linter

`commands.lint` run in the review scratch: `bash -n`, `py_compile`, and `shellcheck -S warning` (installed, ran) are clean, `test_allow_coverage.py` (19) and `test_load_budget.py` (4) are OK, and `migration-check.sh` passes. No findings.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so this was skipped.

## UI inspection

Not run: the diff has no browser UI and `commands.preview` is empty.

## Non-blocking notes

- `tests/acceptance/test_state.py:149`: the "does not block" half of the name holds only against a writer whose fixed temp name happens to be `.checkpoint-stale.tmp`. The implementer's mutant was tuned to that name. A realistic fixed-name writer (for example `checkpoint.json.tmp` opened with `O_EXCL`) would not collide with the test's stale file, so the test would still pass. Naming the stale file after a plausible fixed name, or adding a second one (`checkpoint.json.tmp`), would make it bite more often. No test can cover every fixed name, so this is a note.
- `scripts/state.py:41-42`: the conditional `sys.path.insert(0, HERE)` does nothing. The docstring (line 2) says the caller puts this directory on `sys.path` first, which it must do for `import state` to resolve at all. `declines.py`, the stated docstring shape, has no such insert. Consider dropping it.
- `scripts/refresh.py:76-81`: `write_head` now re-reads the checkpoint inside `update_checkpoint` and does not re-check the `openPRs` shape. If the file changed between `read_checkpoint` and the write so that `openPRs` became a non-object, `record` would raise an uncaught `AttributeError` (a traceback, not `failed`). Only a concurrent writer could cause this, and `design/M6.md` rules one out under the lock, so it is not reachable in production today.

## Coverage

- Files reviewed: all six in the diff.
- Siblings compared: `scripts/declines.py` (docstring shape), `tests/acceptance/test_mdtable.py` (import style), `tests/acceptance/test_allow.py:117-182` (allow test layout), `tests/acceptance/test_merge.py:378-545` (refresh cases).
- Callers checked by grep (no LSP): `write_head`, `recorded_head`, `read_checkpoint`, and `graph_rows` have no other callers of the changed functions.
- REPO.md Review checklist: Every diff (no REPO.md field changed, no migration needed, no prompt touched) and Scripts. For Scripts: there are no git commands, and the one destructive step (`os.replace` over checkpoint.json) runs only after the read and `fn` succeed.
- Not run, per instructions: acceptance tests.

## Required fixes

- [ ] scripts/refresh.py:66 - In `state.checkpoint` (`scripts/state.py:79`), raise `StateError(...) from e`. In `refresh.read_checkpoint`, add `except state.StateError as e: raise Failed("checkpoint.json unreadable: %s" % e.__cause__)` before `except (OSError, ValueError)`, so a malformed-JSON checkpoint prints `checkpoint.json unreadable: <json error>` as at the base, naming the file once.
  criterion: new: `merge.sh refresh` with a checkpoint that is not valid JSON prints `failed` with `checkpoint.json unreadable: <the JSON parser's message>`, naming `checkpoint.json` once, as at the base.
- [ ] tests/acceptance/test_allow.py:185 - Rename `M6ScriptAllowTest` to `PythonScriptAllowTest` (no milestone id in test code), on the same line.
- [ ] tests/acceptance/test_state.py:63 - In the next implementer report's Mutation checks, add one `claim <file:line>` row for each of `test_state.py:63`, `:82`, `:85`, `:158`, and `:181`, each naming the claim in its test name and the failing assertion the recorded break hits (`:64`, `:83`, `:87`, `:162`, `:185`).

## Verdict

verdict: REQUEST_CHANGES
tip: 8942d18c47f2e400db6ad2f89a80d225a3e05a59
text-only: no
