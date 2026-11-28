# ENG-160 implementer report

- Branch eng-160-run-pass-parallel-cap-test-deterministic, tip 64e6712e6967264fab781d6429daabe66479899e, checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-160-run-pass-parallel-cap-test-deterministic

## Files
- tests/acceptance/test_run_pass.py: stub gains a `track` key (registers `running-<rid>` in STUB_DIR, records `peak` concurrent launches in its log record, stays registered until another launch joins or 2 s pass); the barrier wait gets a 30 s give-up; `test_parallel_cap` uses `{"track": True, "barrier": 2}` and asserts `max(peaks) == 2` plus all four tickets `ready`. No `sleep` and no `start`/`end` comparison in the test.

## Tests
- `test_run_pass.py` whole file: 99 tests OK. py_compile of tests/acceptance/*.py OK (full lint command not run as written; shellcheck-dependent part is irrelevant to this change).
- Entries without `track` behave as before (new code is gated; `start`/`end`/`sleep`/`barrier` unchanged except the barrier give-up).
- Invariant encoded: peak concurrent launches never exceeds `--max-parallel` and reaches it (barrier 2 releases only when two run together).

## Mutation checks (run in scratch mutate-ENG-160; tree-record hash before and after: 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f, identical; no provisioning needed, plain python)
| item | break | failing assertion |
|---|---|---|
| test_run_pass.py:872 `assertEqual(max(peaks), 2)` (ignores cap) | run-pass.py `max_workers=4` and `len(running) < 4` | test_run_pass.py:873 `3 != 2` |
| same assertion (serial driver) | `max_workers=1` and `len(running) < 1` | test_run_pass.py:873 `1 != 2` |
A redundant `len(peaks) == 4` assertion no break could fail alone was deleted.

## Notes
- Detection of a cap-ignoring driver relies on the stub's bounded 2 s linger (a cap-ignoring driver starts launch 3 well within it); a correct driver passes regardless of timing since the peak can never exceed the cap. Serial driver: barrier never fills, gives up after 30 s, peak 1.
- Full test file adds about 4 s (two waves lingering 2 s each).
- Codegen/build: none set. CHANGELOG.md no longer exists; no note added.
- Doc claims: one stub comment, "Stay registered until another launch joins, so a driver that ignores its cap shows the overlap." (`test_run_pass.py` STUB track block, true per the loop).
- Unverified assumptions added: none. Out-of-scope findings: none.

## Verdict
verdict: needs_review
tip: 64e6712e6967264fab781d6429daabe66479899e
