# ENG-118 implementer report

- Branch: eng-118-request-loop-test-teardown-race, tip 91a678ed6a7d0cbe6e91e769929199cf56898746, base origin/main 46aff3a
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-118-request-loop-test-teardown-race

## Files
- bot/tests/test_discord.py: RequestLoopTest only. `__init__` wraps every async test body in `quiescent`, which stops the loop and awaits every spawned drive in the body's own event-loop run. `setUp` records spawned processes by patching `asyncio.create_subprocess_exec` and slows the drive stub (`sleep 0.3`) so a leaked child is reliably alive. `asyncTearDown` now fails if a drive is running, the loop is still set, or a sweep happens in a further 0.05 s.
- CHANGELOG.md: Unreleased entry.

## Tests
- `PYTHONPATH=/tmp/d118 python3 -m unittest discover -s bot/tests` (discord.py 2.4.0 installed with uv to /tmp/d118; it was missing): 114 tests OK. Repeated 25 times in one session: 25/25 passed. Python 3.12.3.
- Invariants encoded: no sweep after the body; no drive process alive at tearDown; `tearDown` still calls plain `shutil.rmtree`; existing assertions on starts, logs, and bot.alive untouched.

## Pre-existing tests edited
None changed in assertions. Only the shared stub text gained `sleep 0.3`.

## Doc claims
- Docstring of `quiescent`: "Wraps an async test body so the loop is stopped and every spawned drive has exited in the body's own event-loop run; a later turn would sweep again and spawn more." True per `quiescent` in test_discord.py.
- CHANGELOG bullet: true per same.

## Bug regression
Production code is unchanged and the bug was test-only, so the regression is the new teardown assertions. Scratch checkout regress-eng-118 at base 46aff3a with the new test file copied in: passes (base prod code is the same). With the wrapper disabled (`if False:` in `__init__`, which equals the base test's behavior) running `-k vanishes` there failed: `AssertionError: Lists differ: [532113] != []` ("a spawned drive is still running"). Scratch removed. The race itself was not reproduced; the failing run shows a stray drive alive after the body.

## Mutation checks (file test_discord.py, RequestLoopTest)
- Drop `await self.stop_loop()` from `quiescent`: all 8 async tests fail on "the request loop outlived the test body" (including the vanishes test). Undone.
- Replace it with `self.loop = None` (loop left running): the sweep assertion fails in all 8 tests, e.g. `(8, 0) != (4, 0)` in the vanishes test. Undone.
- Drop the `p.wait()` gather: 6 tests that spawn a drive fail on `[pid, ...] != []` ("a spawned drive is still running"). It first passed with the stub instant, which is why the stub sleeps. Undone.
- I deleted a `len(self.starts)` comparison from the sweep assertion: no break could fail it on its own, since a start requires a sweep.

## Build, lint
No codegen or build set. `python3 -m py_compile bot/*.py` passed. The full lint command was not run (scripts and shellcheck are untouched by this change).

## Invariants
Test-only; no bot behavior changed.

## Unverified assumptions added
None.

## Out-of-scope findings
- A cancellation landing inside `create_subprocess_exec` could leave a process unrecorded; not seen, accepted.
- The flake itself was not reproduced.

## Status
needs_review
