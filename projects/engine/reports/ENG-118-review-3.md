# ENG-118 review 3

Verdict: APPROVE. Branch eng-118-request-loop-test-teardown-race, tip 91a678ed6a7d0cbe6e91e769929199cf56898746, full review against origin/main.
Scratch: review-eng-118 (removed after report).

## Blocking findings
None.

## Acceptance criteria
1. Regression fails at base, passes after: pass. `quiescent` wraps every async test body (so the vanishes test too) and stops the loop in the body's own event-loop run. `asyncTearDown` asserts no drive is running, `self.loop` is None, and no sweep happens in a further 0.05 s. The implementer's record shows the vanishes test failing at the base behavior (wrapper disabled) with `[pid] != []`. My own mutation (replaced `await self.stop_loop()` in `quiescent` with `pass`): 8 failures in the 114-test run, restored.
2. Every real-stub test leaves no running child at tearDown: pass. `spawn` patches `asyncio.create_subprocess_exec` and records each process, and the body wrapper awaits every `p.wait()` (10 s bound). `asyncTearDown` asserts `returncode is None` finds nothing. The stub sleeps 0.3 s, so a leaked child would be alive (the implementer's drop-the-wait mutation fails 6 tests).
3. `tearDown` keeps plain `shutil.rmtree(self.dir)`: pass.
4. Pre-existing assertions on starts, logs, bot.alive unchanged: pass (diff touches only the class scaffolding and the stub text).
5. Unit command repeated: pass. The implementer records 25/25. I ran the full `bot/tests` suite 8 times with discord.py 2.4.0 at /tmp/d118: all OK (114 tests).
6. INVARIANTS: no regression. The "No owner answer is lost" paths match only; `bot/run.py` is untouched and the change is test-only.

Ticket type Bug: test-only fix at the cause the ticket names (loop and children outlive the body). The failing record is in the implementer report. The race itself was not reproduced, which the ticket anticipated.

## Doc claims
- `quiescent` docstring: true (stop_loop then gather of every p.wait() in the wrapped body).
- CHANGELOG bullet: true; it has an Unreleased entry.

## Linter
`py_compile bot/*.py` passes. The scripts and shellcheck parts are untouched by the diff. No lint on the rest was needed.

## Review bot
REPO.md has no `reviewBot` block, so the section is skipped.

## Conventions and correctness
- The `__init__` wrapping through `setattr` is unusual but works on IsolatedAsyncioTestCase (verified by running). The sibling classes in the file have no similar need.
- `self.loop` and `self.procs` are set in setUp, and `spawn` is restored by addCleanup. `run_loop` still calls `stop_loop` first, so restarts inside one body are fine.
- Mock lifetime: the `create_subprocess_exec` patch is process-global (asyncio module) but covers only the test's duration.

## Non-blocking notes
- A cancel landing inside `create_subprocess_exec` before `spawn` appends could leave an unrecorded child (implementer already noted; not seen).
- Test-body failures still run `asyncTearDown` assertions, which can add noise but not hide the primary failure.

## Coverage
Reviewed CHANGELOG.md and bot/tests/test_discord.py in full diff, plus `bot/run.py` start_drive and request_loop. REVIEW.md does not exist. Review checklist items for REPO.md fields, migrations, and plugin paths do not apply (no such changes). No UI.
