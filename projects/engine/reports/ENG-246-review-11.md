# ENG-246 review 11

- Branch `eng-246-state-py-shared-state-reader`, tip `fe039ca95a3e7de5745c2a02d68bac1e8a265403`, base `origin/main`. Full review after rework 2 (bounced tip `f4e782e`, review 9). The task checkout's tip matches.
- Diff (`origin/main...HEAD`): `scripts/state.py` (new), `scripts/next.py`, `scripts/refresh.py`, `scripts/allow.sh`, `tests/acceptance/test_state.py` (new), `tests/acceptance/test_allow.py`, `tests/acceptance/test_merge.py`. The rework delta (`f4e782e..fe039ca`) touches only `tests/acceptance/test_state.py`.

## Rework 2 Required fixes

- [x] `tests/acceptance/test_state.py:150` `test_a_stale_temp_does_not_block_or_leak`: all five steps are there.
  - Step 1 is `:151` (`{}`).
  - Step 2 is `:152-155`, the subprocess that patches `os.replace` to `os._exit(3)`, with the dictated argv.
  - Step 3 is `:156-158`: return code 3, one temp, target still `{}`.
  - Step 4 is `:159-162`, the `try`/`except OSError` that calls `self.fail`.
  - Step 5 is `:163`, the target equal to `{"openPRs": {"5": {"headSha": "abcdef0"}}}`.
  - By reading, the fixed-name writer this must fail on (`path + ".tmp"` opened `O_WRONLY|O_CREAT|O_EXCL`) breaks the test as required. The crashed child leaves `checkpoint.json.tmp`, which `temps()` counts at `:157`. The second write then raises `FileExistsError`, which `:162` turns into a failure.
  - The implementer-10 record has the claim rows. "Does not block" fails at `:162` (the `self.fail` line) and "does not leak" fails at `:163`. There are item rows for `:156`, `:157`, `:158`, `:163`, and `:164`.

## Blocking findings

None.

## Acceptance criteria

1. (respec 2) `state.graph`: **pass**.
   - Code: `state.py:55-64` takes the first `id`-headed table's header and keeps same-header rows with an id.
   - `mdtable.rows(text, {"id"}, where=path)` is strict, so a malformed row in any `id` table raises.
   - Tests: `test_state.py:38`, `:45`, `:51` (three subTests, error names the file), and `:64`.
2. `state.deps`: **pass**. Covered by the table at `test_state.py:69`.
3. `state.checkpoint`: **pass**. Covered by `test_state.py:83`, `:86`, `:90`, and `:97`.
4. `state.recorded_head`: **pass**. The table at `test_state.py:108` covers 7 and 40 hex digits, uppercase, non-hex, a short value, trailing junk, an int, another PR, a missing `headSha`, and wrong-typed `openPRs` and entry.
5. `state.update_checkpoint`: **pass**.
   - Code: `fn` runs before `mkstemp`, the temp name is unique, the mode is kept (`0o644` when the file is new), and `except BaseException` unlinks the temp.
   - Tests: `:137`, `:144`, `:150` (now able to fail for a fixed-name writer), `:166`, `:172`, and `:189`.
6. `state.run_logs`: **pass**. Covered by `test_state.py:197`: files are created in reverse name order, and the result is `[]` before `reports/` exists.
7. `next.py` unchanged: **pass**, by reading.
   - Missing graph: `([], [])` as before. `next.read` gave `""` on `FileNotFoundError`; other `OSError`s propagated before and still do.
   - Missing checkpoint: now `{"openPRs": {}}`. `open_prs` is only tested for truthiness (`next.py:408`).
   - Malformed JSON or non-UTF-8 gives `StateError`, which reads as `{}`. `NotAnObject` becomes `Failure("checkpoint.json is not a JSON object")`.
   - A `TableError` still becomes `graph_error`.
   - `test_next.py` is untouched.
8. `merge.sh refresh` as before: **pass**.
   - The write goes through `update_checkpoint`, which re-reads the file, so `rerunTally` and other keys are kept.
   - Shape failures raise `Failed` in `read_checkpoint` (`refresh.py:154`), before `read_pr`.
   - A write failure maps to "could not record head" or "pushed head ... but did not record it". The write path catches `(OSError, state.StateError)`.
   - The only `test_merge.py` change adds a test (`:547`); no assertion is edited.
9. `allow.sh --print` rules: **pass**. The seven rules are at `allow.sh:88-94`, covered by `test_allow.py:194` and `:202`. `test_allow_coverage.py` passes (it ran in lint).
10. (respec 1) No collision with a bot module: **pass**. `test_allow.py:207` globs `bot/*.py` at run time and asserts `intake.py` is present. It then intersects the result with the printed rule names plus `state.py` and `automerge.py`.
11. (rework 1) Malformed-JSON message: **pass**. `refresh.py:67` prints `e.__cause__`, and `state.py:79` raises `from e`. `test_merge.py:547` pins the parser message and a single `checkpoint.json`.
12. No INVARIANTS.md regressions: **pass** (below).

## Invariants touched

- Merging stays gated (`scripts/**`): **holds**. The diff adds no `gh pr create`, `ready`, or `merge`.
- No owner answer is lost: **holds**. `bot/**` is untouched, and no new script name equals a module in `bot/`.
- State upgrades are never skipped: **holds**. `scripts/state.py` does not match `scripts/*state*.sh`, and no state format, field, or layout changes.
- Rules agree across agents and Plugin paths stay portable: not touched, since no prompt file changed.

## Spec checklist

- Contracts: the `checkpoint.json` keys match CONTEXT.md Key surfaces, and the functions match the `scripts/state.py` table in `design/M6.md`. `NotAnObject(StateError)` is the subclass the ticket allows.
- Scope: nothing out of scope is implemented (no other M6 script, no `manage.md`, `control.py`, or shell reader change).
- Open questions: none. No invented constant (`0o644` comes from the base `write_head`).
- Naming: fine. Engine invariants: the gh-pr item holds; no other item's paths match.

## Mutation record

- I ran `mutation-items.sh check <task checkout> origin/main` over `ENG-246-implementer-6.md`, `-8.md`, and `-10.md`. It printed nothing and exited 0, so every item has a row and the newest hash is current.
- No acceptance-test report exists, so I passed no `--skip-hash` and no `--skip-item`.
- By reading, each test name's claims have claim rows whose failing line is an assertion that checks that claim. The `:150` rows now cite `:162` and `:163`. Implementer-10 re-recorded the line-shifted `test_state.py` rows; the `test_allow.py` and `test_merge.py` rows are unchanged from implementer-8, and those files did not change since.

## Linter

I ran `commands.lint` in the review scratch through `run.sh`. It exited 0:
- `bash -n`, `py_compile`, and `shellcheck -S warning` are clean (shellcheck was present and ran).
- `test_allow_coverage.py` (19 tests) and `test_load_budget.py` (4 tests) are OK.
- `migration-check.sh` passes.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so I skipped this.

## UI inspection

Not run: the diff has no browser UI and `commands.preview` is empty.

## Non-blocking notes

- `tests/acceptance/test_state.py:155`: the `subprocess.run` has no `timeout`. The child is trivial, but a bound would match common.md Processes.
- `tests/acceptance/test_state.py:164`: the assertion that the stale temp still exists goes beyond the ticket. The ticket does not forbid cleaning up a stale temp. Keeping it is still the safer behavior, since deleting every `.tmp` could remove a concurrent writer's temp.
- Carried from review 9, all unchanged code:
  - `scripts/state.py:41-42`: the conditional `sys.path` insert does nothing.
  - `scripts/refresh.py:68`: `ValueError` is now unreachable there.
  - `scripts/refresh.py:81`: `record` does not re-check the `openPRs` shape on the re-read. Only a concurrent writer could trigger this, and the manager lock rules one out.
  - `test_state.py:197`: no separate case for a `reports/` dir that exists but holds no run logs.

## Coverage

- Files reviewed: all seven in the diff, plus `scripts/next.py` `read`, `open_prs` use, and the callers of the changed functions (by grep; no LSP).
- Siblings: `scripts/declines.py` (docstring shape), `tests/acceptance/test_lock.py` (ScratchCase exemplar), and `tests/acceptance/test_allow.py:117-182`.
- REPO.md Review checklist:
  - Every diff: no REPO.md field or format changed, and no prompt changed.
  - Scripts: `state.py` is import-only and runs no git command. Its one destructive step (`os.replace`) runs only after the read and `fn` succeed. No other section's `Paths:` match.
- Not run, per instructions: acceptance tests and mutations.

## Verdict

verdict: APPROVE
tip: fe039ca95a3e7de5745c2a02d68bac1e8a265403
