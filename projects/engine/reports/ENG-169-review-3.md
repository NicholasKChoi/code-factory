# ENG-169 review 3

Branch eng-169-run-pass-log-name, tip 24c9e615f0846b3c23fdb2d17fb141182e733b7e, base origin/main. Full review (not delta).

## Verdict: REQUEST CHANGES

## Blocking findings

1. `CHANGELOG.md` (## Unreleased) - checklist(Every diff: CHANGELOG entry) (text) - the diff touches only `scripts/run-pass.py` and `tests/acceptance/test_run_pass.py`; `## Unreleased` has no entry for the run-pass log name change, which CLAUDE.md and the REPO.md "Every diff" checklist require. Direction: add this bullet to `## Unreleased`:
   "`scripts/run-pass.py` names its run log `run-YYYYMMDD-HHMMSS.md` (seconds) and creates it no-clobber, so two passes that start in the same minute no longer append into one log. When the name is taken it adds a two-digit counter suffix (`_01` to `_99`, sorting after the plain name and before the next second's), the rule `commands/manage.md` Run log states; past `_99` the pass fails as a driver error before its first change and overwrites nothing."
   Facts to keep: seconds in name; no-clobber; `_01`..`_99` suffix and sort order; driver error past `_99`.

## Spec gaps
None.

## Acceptance criteria
1. Seconds in name: pass. `test_name_has_seconds` (regex `^run-\d{8}-\d{6}\.md$`); implementer record shows it fails at base (`run-20261128-1004.md`).
2. Existing log untouched, `_01` then `_02`: pass. `test_taken_name_is_not_appended_to` and `test_taken_suffix_moves_to_the_next`, with a fixed clock, check the old content is unchanged and the new file starts with `mode: run`. Base failure recorded.
3. Sort order: pass. `test_names_sort_by_second_then_counter` sorts plain, `_01`, and the next second's name from `log_name`; mutation 3 (`-NN`) fails it.
4. All 100 names taken: pass. `test_every_name_taken_is_a_driver_error` checks exit 1, result `error`, "driver error" reason, and that every file is unchanged. `create_log` raises `DriverError` after `range(100)`; `dirty` is now set only after the file exists, so no change happens before the error.
5. Docstring: pass. It states seconds name, no-clobber, `_01` to `_99`, and the driver error past `_99`; this matches `commands/manage.md` Run log (lines 395-400).
6. Pre-existing tests unchanged, and the suite passes: pass. The diff only adds `FIXED_CLOCK` and `LogNameTest`. I ran `python3 -m unittest discover -s tests/acceptance -p test_run_pass.py` once (the spec file the implementer added to): 71 OK. I did not run the full acceptance suite.
7. INVARIANTS: Merging stays gated holds (no `gh` call touched). Run-log rule agreement holds (`commands/manage.md` not edited and consistent).

## Mutation record
Every added test has a failing break in implementer-2 (breaks 1-5, each on its own named assertion). Bug-type regression at base is recorded with named assertions. The `range(99)` break is unkillable by design (noted by the implementer).

## Lint
`python3 -m py_compile bot/*.py scripts/*.py tests/acceptance/*.py`: clean. No shell files changed; I did not run shellcheck.

## Bot
No `reviewBot` block in REPO.md; section skipped.

## Conventions and correctness
`create_log` and `log_name` match the script's plain-function style. `with f` closes the handle, and `FileExistsError` is the only exception swallowed. The tests follow `RunPassCase` helpers and use one test per case with no copied blocks. No UI diff.

## Non-blocking notes
- No test exercises `_99` as a usable name (a `range(99)` mutant survives); the ticket only requires failure past `_99`, so this is a note.

## Coverage
Reviewed both changed files in full and the `commands/manage.md` Run log text. Not reviewed: the other readers of run logs (the ticket says no change is needed).
