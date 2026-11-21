# ENG-118: Stop RequestLoopTest's background sweeps and spawned drives before its temp dir is removed

- **Type**: Bug
- **Component**: bot
- **Milestone**: none
- **Priority**: low
- **Risk**: low
- **Invariants**: No owner answer is lost (path match only; the change is test-only and alters no bot behavior)
- **Unverified assumptions**: none
- **LOC estimate**: 30 (bot/tests/test_discord.py: RequestLoopTest setUp, tearDown, asyncTearDown, stop_loop, and the vanishes test; tests only, no business logic)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md standalone bug; babysitter pr-166 (CI run 44943590802, passed on rerun)

## Context

`RequestLoopTest.test_a_request_that_vanishes_before_the_remove_starts_nothing` failed once in CI in `tearDown` with `shutil.rmtree(self.dir)` raising `OSError: [Errno 39] Directory not empty`; the rerun passed. The flake is test-only: `bot/run.py` is not at fault.

Cause (best-supported, not reproduced: discord.py is not installed in the author's environment, and the failure is a timing race seen once). `RequestLoopTest` starts `run.request_loop` as a background task (`run_loop`) and stops it only in `asyncTearDown`. On Python 3.11+, `IsolatedAsyncioTestCase` runs the test body, `asyncTearDown`, and `tearDown` as separate event-loop runs, so the loop keeps sweeping (interval 0.01 s) between the body's end and `asyncTearDown`. In the vanishes test, `os.remove` is patched to raise `FileNotFoundError`, so the request file is still on disk when the patch exits. A sweep that runs after the patch exits finds the request, removes it, and calls the real `run.start_drive`, which spawns a detached `bash` running the `drive.sh` stub (it appends to `self.dir/called`) with `drive-loop.log` as stdout. That child, and any `write_alive` tempfile in `self.dir/xdg`, can create a file while `shutil.rmtree` walks the dir, which gives ENOTEMPTY. The `assertEqual(self.starts, [])` runs before that sweep, so the test passes while the stray start happens. The same exposure exists in every test of the class that lets `start_drive` spawn the real stub: nothing waits for the detached child before `rmtree`.

Ruled out: `bot/run.py` `take_request` and `write_alive` (a failed start drops the request by design; `write_alive` uses `os.replace` in `intake.state_dir()`); the `os.remove` patch leaking past the `with` block (it exits before teardown, and `shutil.rmtree` does not use `os.remove`).

The tests did not catch it because nothing asserts the dir is quiescent after the body; the failure needs a sweep or child to land inside the `rmtree` window.

## Scope

In `bot/tests/test_discord.py`, class `RequestLoopTest`:

- Stop the background request loop at the end of every test body, before any further event-loop turn can run a sweep. Examples: stop it inside the vanishes test after its assertions, or make the loop's lifetime scoped to `run_loop` users through a context manager or `addAsyncCleanup`-style hook that runs before the dir removal. The fix must cover every test in the class that calls `run_loop`, not only the vanishes test.
- Wait for every drive process the real `run.start_drive` spawns during a test to exit before `tearDown` removes `self.dir`. `run.start_drive` discards the subprocess handle; the test's wrapper `start_drive` (which calls `self.real_start`) is the place to capture what is needed, for example by observing the stub's effect or by tracking spawned processes through a patch of `asyncio.create_subprocess_exec` that records and awaits the process.
- `tearDown` removes the dir only after the above; do not paper over it with `ignore_errors=True` or a retry on `rmtree`.
- The sibling classes with the same `shutil.rmtree` in `tearDown` start no detached process; leave them alone.

**Out of scope:** changing `bot/run.py`; the other test classes in the file; the unit command or CI config.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] A regression test in `RequestLoopTest` fails at the base and passes after the fix: with a request left on disk (as the vanishes test leaves it, `os.remove` raising `FileNotFoundError`), after the test body returns and the harness runs its remaining event-loop turns, no further `start_drive` call is recorded and no process spawned by `start_drive` is still running. The test must not pass if the loop is still sweeping after the body.
- [ ] Every test in `RequestLoopTest` that starts the real stub leaves no running child process when `tearDown` removes `self.dir`; a test fails if a spawned drive is still alive at that point.
- [ ] `tearDown` still calls `shutil.rmtree` without `ignore_errors` or a retry.
- [ ] Pre-existing tests in the class keep their assertions on `starts`, log output, and `bot.alive`.
- [ ] `python3 -m unittest discover -s bot/tests` passes in an environment with `bot/requirements.txt` installed, repeated many times in one session (the implementer records the count and result in the report).
- [ ] No INVARIANTS.md regressions

## Open questions

none
