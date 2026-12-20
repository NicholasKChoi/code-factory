# ENG-246 review 9

- Branch `eng-246-state-py-shared-state-reader`, tip `f4e782e40bdbe8b23935f1c9513279338996d960`, base `origin/main`. This is a full review, after rework 1 bounced tip `8942d18`.
- Diff: `scripts/state.py` (new), `scripts/next.py`, `scripts/refresh.py`, `scripts/allow.sh`, `tests/acceptance/test_state.py` (new), `tests/acceptance/test_allow.py`, `tests/acceptance/test_merge.py`.
- Rework 1 Required fixes: all three landed. `refresh.read_checkpoint` now prints `e.__cause__`, and `state.checkpoint` raises `... from e`. The class is renamed `PythonScriptAllowTest`. The implementer-8 record has claim rows for `test_state.py:63`, `:82`, `:85`, `:158`, and `:181`.

## Blocking findings

1. `tests/acceptance/test_state.py:149` - test - The "does not block" claim in `test_a_stale_temp_does_not_block_or_leak` can only fail for a writer whose temp name is exactly `.checkpoint-stale.tmp`. The test plants its own stale file under that name, which no real fixed-name writer would use. The realistic rejected alternative uses a fixed temp name such as `checkpoint.json.tmp`, opened with `O_EXCL`. That writer never collides with the planted file, so the test passes against it.
   - Probe: I swapped the `mkstemp` at `scripts/state.py:96` for `tmp = path + ".tmp"; fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)`. The planted-file test passes with this swap, by reading: the write succeeds, the target holds the change, and `.checkpoint-stale.tmp` is untouched.
   - A temp left by a real crashed `update_checkpoint`, by contrast, blocks the next write with `FileExistsError(17)`. The probe ran this in `/tmp/review-ENG-246/probe.py`: a child process patches `os.replace` to `os._exit(3)`.
   - The record's claim row for this claim (`ENG-246-implementer-8.md`, "claim tests/acceptance/test_state.py:149 a stale temp does not block") names `:152` as its failing line. `:152` is the `update_checkpoint` call, not an assertion.
   - This is criterion 5's "replaces the file even when a stale temp file from an earlier crash sits in the directory". A test that cannot fail for the realistic wrong implementation is blocking (Bar).
   - Direction: make the stale temp come from a crashed `update_checkpoint` itself, so it carries whatever name the writer uses.
     - Step 1: write `checkpoint.json` = `{}`.
     - Step 2: run `[sys.executable, "-c", "import os, sys; sys.path.insert(0, sys.argv[1]); import state; os.replace = lambda *a: os._exit(3); state.update_checkpoint(sys.argv[2], lambda cp: cp.update(crashed=1))", <PLUGIN_ROOT>/scripts, self.project]` with `subprocess.run`.
     - Step 3 (preconditions): assert the return code is `3`, `len(self.temps()) == 1` (it was `[]` before the crash), and the target still reads `{}`.
     - Step 4: call `state.update_checkpoint(self.project, self.setter)` inside `try`, with `except OSError as e: self.fail("blocked by the crashed write's temp: %s" % e)`.
     - Step 5: assert the target reads `{"openPRs": {"5": {"headSha": "abcdef0"}}}`. It was `{}` before the call.
   - The break this fails on: `scripts/state.py:96`, the fixed-name `O_EXCL` writer above, fails at the `self.fail` line. Verified: on the current code the second write succeeds, and under the break it raises `FileExistsError`.
   - Keep or drop the planted `.checkpoint-stale.tmp` assertions (`:154`, `:156`) as you like. Record the new test's items and its "does not block" and "does not leak" claim rows in the next implementer report. The "does not block" row's failing line must be the `self.fail` line.

## Acceptance criteria

1. (respec 2) `state.graph`: **pass**.
   - Code: `state.py:55-64` takes `cols` from the first `id`-headed table. It keeps same-header rows with a non-empty id. `mdtable.rows(text, {"id"}, where=path)` is strict by default (`mdtable.py:55`), so a malformed row in any `id`-column table raises.
   - Tests: `test_state.py:37`, `:44`, `:50` (three subTests; the error names the file), `:63`.
2. `state.deps`: **pass**. Covered by the table at `test_state.py:68`.
3. `state.checkpoint`: **pass**. Covered by `test_state.py:82`, `:85`, `:89`, and `:96`.
4. `state.recorded_head`: **pass**. The table at `test_state.py:107` covers 7 and 40 hex digits, uppercase, non-hex, trailing non-hex, an int, a missing entry or `headSha`, and a wrong-typed `openPRs` or entry.
5. `state.update_checkpoint`: **fail on test evidence**. The code meets the criterion: the read and `fn` run before `mkstemp`, the temp name is unique, the mode is kept (`0o644` when new), and `except BaseException` unlinks the temp. However, the stale-temp half has no test that can fail for a fixed-name writer (finding 1). The other halves are covered by `:136`, `:143`, `:158`, `:164`, and `:181`.
6. `state.run_logs`: **pass**. Covered by `test_state.py:189`: the files are created in reverse name order, and the result is `[]` before `reports/` exists. "`reports/` holds none" is not tested on its own. The glob plainly gives `[]` there (read from code).
7. `next.py` unchanged: **pass**, by reading.
   - A missing checkpoint now reads as `{"openPRs": {}}` rather than `{}`. `open_prs` is only tested for truthiness (`next.py:408`), and `recorded_head` gives `None` either way.
   - Malformed JSON and non-UTF-8 files give `StateError`, which reads as `{}`. `NotAnObject` becomes `Failure("checkpoint.json is not a JSON object")`.
   - A `TableError` still sets `graph_error` (`next.py:273-275`), and `candidates` still exits 1 (`next.py:529`).
   - No `test_next.py` assertion is edited.
8. `merge.sh refresh` behaves as before: **pass**.
   - The write goes through `update_checkpoint`, which re-reads and keeps every other key.
   - The shape failures still raise `Failed` in `read_checkpoint`, before `read_pr`'s gh call.
   - A failed write maps to "could not record head" or "pushed head ... but did not record it". The write path catches `(OSError, state.StateError)`.
   - No pre-existing `test_merge.py` assertion is edited; the diff only adds `:547`.
9. `allow.sh --print` rules: **pass**. The seven rules are at `allow.sh:88-94`, and `test_allow.py:194` and `:202` cover them. `commands.lint` runs `test_allow_coverage.py`, which passes.
10. (respec 1) No collision with a bot module: **pass**. `test_allow.py:207` globs `bot/*.py` at run time, asserts `intake.py` is present, and intersects the result with the rule names plus `state.py` and `automerge.py`.
11. (rework 1) Malformed-JSON message: **pass**. Probe through `refresh.read_checkpoint` at the tip:
    - `{` gives `checkpoint.json unreadable: Expecting property name enclosed in double quotes: line 1 column 2 (char 1)`.
    - `\xff` gives `checkpoint.json unreadable: 'utf-8' codec can't decode byte 0xff in position 0: invalid start byte`.
    - Both name the file once, as at the base. `test_merge.py:547` pins this; its `:551` count assertion would fail on the doubled prefix.
12. No INVARIANTS.md regressions: **pass** (below).

## Invariants touched

- Merging stays gated (`scripts/**`): **holds**. The diff adds no `gh pr create/ready/merge`, and `refresh.py`'s gh calls are unchanged.
- No owner answer is lost (`bot/**` is untouched, but name shadowing could still reach it): **holds**. No new script name equals a module in `bot/` (`board`, `discord_transport`, `fake`, `intake`, `run`, `slash`, `sync`). Nothing under `bot/` imports a top-level `state`: the bot tests import `state_home`, a different name.
- State upgrades are never skipped: **holds**. `scripts/state.py` does not match `scripts/*state*.sh`, and no state format, field, or layout changes.
- Rules agree across agents and Plugin paths stay portable: not touched, since no prompt file changed.

## Spec checklist

- Contracts: the `checkpoint.json` keys (`openPRs`, `headSha`, `rerunTally`) match CONTEXT.md Key surfaces. The functions and signatures match the `scripts/state.py` table in `design/M6.md`. `NotAnObject(StateError)` is the subclass the ticket allows.
- Scope: no other M6 script, no `manage.md` change, and no `control.py`, `driver-handoff.py`, or shell reader moved.
- Open questions: none to answer. No constant is invented: `0o644` comes from the base `write_head`.
- Naming: fine.
- Engine invariants: the gh-pr item holds; the other items do not match these paths.

## Mutation record

- I ran `mutation-items.sh check <task checkout> origin/main ENG-246-implementer-6.md ENG-246-implementer-8.md`. It printed nothing and exited 0, so every item has an item row and the newest hash (`af0b341fed25868f` at `f4e782e`) is current.
- No acceptance-test report exists, so I passed no `--skip-hash` and no `--skip-item`.
- By reading, every test item has claim rows for its name's claims, including the new `test_merge.py:547` ("the parser's message" at `:550`, "names the file once" at `:551`).
- The exception is the `:149` "does not block" row. Its failing line `:152` is not an assertion, and the recorded break was tuned to the planted file's name (finding 1).
- The rejected alternatives were run as working implementations: `first=True`, merging a different header, an mtime sort, and `match` instead of `fullmatch`.

## Linter

I ran `commands.lint` in the review scratch through `run.sh`. It exited 0:
- `bash -n`, `py_compile`, and `shellcheck -S warning` (present at `/usr/bin/shellcheck`, and it ran) are clean.
- `test_allow_coverage.py` (19 tests) and `test_load_budget.py` (4 tests) are OK.
- `migration-check.sh` passes.

No findings.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so I skipped this.

## UI inspection

Not run: the diff has no browser UI and `commands.preview` is empty.

## Non-blocking notes

- `scripts/state.py:41-42`: the conditional `sys.path.insert(0, HERE)` does nothing. The docstring (line 2) says the caller puts this directory on `sys.path` first, which the caller must do anyway for `import state` to resolve. `declines.py`, whose docstring shape this module follows, has no such insert.
- `scripts/refresh.py:68`: `ValueError` in `except (OSError, ValueError)` is now unreachable. `state.checkpoint` turns every `ValueError` from `json.load` into `StateError`, which is caught on the line above. Only `OSError` (permission, is-a-directory) still reaches this clause.
- `scripts/refresh.py:78-83`: `write_head` re-reads the checkpoint inside `update_checkpoint` and does not re-check the `openPRs` shape. If a concurrent writer replaced `openPRs` with a non-object between `read_checkpoint` and the write, `record` would raise an uncaught `AttributeError`. The re-read is also a small behavior change from the base, a benign one: a key another writer added during the push poll is kept rather than overwritten. The manager lock rules out a concurrent writer in production today.
- `tests/acceptance/test_state.py:189`: criterion 6's "`reports/` holds none" case (the directory exists but has no `run-*.md`) has no separate test.

## Coverage

- Files reviewed: all seven in the diff, plus `scripts/mdtable.py`, the `scripts/declines.py` header, and the helpers in `tests/acceptance/test_merge.py:315-381`.
- Siblings compared:
  - `scripts/declines.py`: docstring shape.
  - `tests/acceptance/test_mdtable.py:1-8`: import style.
  - `tests/acceptance/test_allow.py:117-182`: allow test layout (`AllowPrintTest`, `RunPassAllowTest`).
  - `tests/acceptance/test_merge.py:520-545`: refresh failure cases.
- Callers, checked by grep (no LSP): `graph_rows` (`next.py:273`, `:529`), `read_checkpoint`, `write_head`, and `recorded_head`. None has a caller outside the changed files.
- REPO.md Review checklist:
  - Every diff: no REPO.md field or format changed, so no migration is needed, and no prompt is touched.
  - Scripts: `state.py` is import-only with no usage header and no git command. Its one destructive step (`os.replace` over `checkpoint.json`) runs only after the read and `fn` succeed. No other section's `Paths:` match.
- Not run, per instructions: acceptance tests. My probes ran only in `/tmp/review-ENG-246` (on a copy of the scratch's `scripts/`) and on the review scratch.

## Required fixes

- [ ] tests/acceptance/test_state.py:149 - Rewrite `test_a_stale_temp_does_not_block_or_leak` so the stale temp is left by a crashed `update_checkpoint`, not planted under a fixed name.
  - Step 1: write `checkpoint.json` = `{}`.
  - Step 2: run `subprocess.run([sys.executable, "-c", "import os, sys; sys.path.insert(0, sys.argv[1]); import state; os.replace = lambda *a: os._exit(3); state.update_checkpoint(sys.argv[2], lambda cp: cp.update(crashed=1))", os.path.join(PLUGIN_ROOT, "scripts"), self.project])`.
  - Step 3: assert return code `3`, `len(self.temps()) == 1`, and the target still `{}`.
  - Step 4: call `state.update_checkpoint(self.project, self.setter)` inside `try`, with `except OSError as e: self.fail(...)`.
  - Step 5: assert the target reads `{"openPRs": {"5": {"headSha": "abcdef0"}}}` (it was `{}` before the call).
  - The test must fail when `scripts/state.py:96`'s `mkstemp` is replaced by a fixed `path + ".tmp"` opened with `O_WRONLY | O_CREAT | O_EXCL` (`FileExistsError` hits the `self.fail` line).
  - Record the new test's items and its "does not block" and "does not leak" claim rows in the next implementer report, with the `self.fail` line as the "does not block" failing line.

## Verdict

verdict: REQUEST_CHANGES
tip: f4e782e40bdbe8b23935f1c9513279338996d960
text-only: no
