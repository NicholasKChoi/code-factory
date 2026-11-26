# ENG-160: Make the run-pass parallel-cap test deterministic

- **Type**: Chore
- **Component**: scripts
- **Milestone**: none
- **Priority**: low
- **Risk**: low
- **Invariants**: Merging stays gated (`scripts/**`; the change touches only a test and adds no PR step)
- **Unverified assumptions**: none
- **LOC estimate**: 0 (test-only: `test_parallel_cap` and the stub claude in `tests/acceptance/test_run_pass.py`; no business logic)
- **Depends on**: ENG-153
- **On merge**: none
- **Source**: BACKLOG.md item (follow-up of ENG-153, acceptance-test-12)

## Context

`LaunchTest.test_parallel_cap` in `tests/acceptance/test_run_pass.py` (not yet on `main`; read at the ENG-153 branch tip) decides the `--max-parallel` cap from wall-clock spans: the stub claude records `start` and `end` with `time.time()` around a one-second sleep, and the test counts how many spans contain each start. Under full-suite load it failed once ("3 not less than or equal to 2") and passed on rerun, so the test's outcome depends on scheduling, not only on the cap. This is a test hygiene change: no driver behavior changes.

## Scope

- Rework `test_parallel_cap` so its result does not depend on elapsed time or clock comparisons. The stub (`STUB` in the same file) observes concurrency itself, for example by registering each running launch in `STUB_DIR` on entry and recording how many are registered at that moment, so the test asserts on the peak count of simultaneously running launches. Changes to the stub keep every other test's behavior: entries that set no new key behave as today.
- The test also proves the cap is reached, not only respected (a driver that ran launches one at a time must fail it), without a sleep: for example with the stub's existing `barrier` entry, which blocks until that many launches have arrived. A hang on a broken driver is bounded by the harness's existing subprocess timeout or by a timeout the stub adds.
- Remove the `sleep` and the `start`/`end` span comparison from this test. Other tests that use `sleep` or the recorded `start`/`end` keep their assertions and the keys they read.
- Search found no doc, command, or pipeline text that describes this test (`grep -rn "parallel_cap" docs README.md commands agents pipelines references scripts` finds nothing). `CHANGELOG.md` `## Unreleased`: add a one-line note under the test-hygiene wording the file already uses, if the changelog lists test changes; otherwise none needed.
- If the deterministic version still fails intermittently, the cause is in `Pass`'s launch layer (`scripts/run-pass.py`, new at the base, added by ENG-152; the executor loop around `max_parallel`), not the test: report it with evidence instead of loosening the assertion.

**Out of scope:** any change to `scripts/run-pass.py`; the other timing-based tests in the file (`sleep` at the lock-lease and limit tests); the `test_barrier_no_lost_write` test.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `test_parallel_cap` asserts the peak number of concurrently running launches is at most the `--max-parallel` value and that the value is reached, from observations the stub records at run time; it compares no `time.time()` values and relies on no sleep to create overlap.
- [ ] A driver whose cap is broken either way fails the test: one that ignores the cap (all four launches at once) and one that runs launches serially. The implementer checks both with a mutation of `max_parallel` handling in a scratch checkout and records the result.
- [ ] Pre-existing tests in the file keep their assertions and pass, including every test that reads the stub's `start`, `end`, `sleep`, or `barrier` entries.
- [ ] The test ends with all four tickets `ready`, as before.
- [ ] No INVARIANTS.md regressions

## Open questions

none
