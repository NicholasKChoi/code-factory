# ENG-160 review 3

Branch eng-160-run-pass-parallel-cap-test-deterministic, tip 64e6712e6967264fab781d6429daabe66479899e, base origin/main. Full review (no earlier approved tip given).

## Blocking findings

none

## Acceptance criteria
1. Pass. `test_parallel_cap` (test_run_pass.py:866-874) asserts `max(peaks) == 2`, using the stub's `peak` from `running-<rid>` files, with `barrier: 2` so the cap is reached. The test has no `time.time()` comparison and no sleep. The stub's bounded 2 s wait for a third launch only controls how long a launch stays registered. A correct driver never exceeds the cap, so it cannot flake.
2. Pass on the record. Implementer rows: a driver that ignores the cap (`max_workers=4`) fails at :873 with `3 != 2`; a serial driver (`max_workers=1`) fails at :873 with `1 != 2`. I ran no mutation (review rule).
3. Pass. All 99 tests in test_run_pass.py pass (my run, 101 s). The new stub code is gated on `track`, and the barrier give-up is the only change to existing behavior.
4. Pass. The test still asserts ENG-1..4 are `ready`.
5. Pass. The diff touches only a test file; the Merging-stays-gated invariant is unaffected.

## Mutation record
`mutation-items.sh` lists one item, `test_run_pass.py:872 assertEqual(max(peaks), 2)`. The implementer's two rows fail on :873, the assertion's own line (the printed 872 vs 873 is the same statement). Matches.

## Chore check
No pre-existing assertion changed except in `test_parallel_cap`, which the ticket scopes. The other tests are untouched. No owner-visible behavior changes.

## Lint, bot, conventions
- `py_compile` OK. No reviewBot run (not configured in this review).
- The stub's `track` block follows the existing stub style (`barrier`, file registration in STUB_DIR).
- The one added comment states a real constraint. No ticket ids or factory pointers in the shipped code.

## Non-blocking notes
- Detecting a cap-ignoring driver depends on the stub's 2 s linger. A heavily loaded machine could fail to catch a broken driver; it cannot cause a false failure of a correct one.
- A 30 s barrier give-up now bounds a serial driver's hang.

## Verdict
verdict: APPROVE
tip: 64e6712e6967264fab781d6429daabe66479899e
