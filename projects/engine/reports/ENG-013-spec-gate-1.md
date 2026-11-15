# ENG-013 spec gate 1

**Verdict**: NEEDS_SPEC

Checked against origin/main. Grounding is correct: the renewer subshell (drive-loop.sh lines 70-72), both kill sites (EXIT trap line 73, pre-exec handoff line 224), and the file-workaround comment in `DriveLoopTest.drive` all exist as described. Risk, invariants, On merge, docs, and unverified assumptions are fine.

## Gaps

1. Acceptance criteria 1 - "a test using a pipe fails at the base because the capture waits for the renewer's sleep" - cannot hold as written. `TIMEOUT` in `tests/acceptance/fixture.py` is 60 s and the renewer's sleep is 20 s, so a plain pipe capture at the base only runs 20 s longer and still passes. An implementer would guess at the assertion. Proposed fix: state that the pipe test bounds the run below the renewer interval (for example `subprocess.run(..., timeout=<value below 20>)`, or asserts elapsed time is below the interval), so it fails at the base and passes after the fix. Name the bound as a rule, "well under the 20 s renew interval".
2. Acceptance criteria 2 - "or the test states why that path cannot hold the pipe" - is an escape hatch. The path can hold the pipe: the old renewer's sleep is killed only as a subshell, and the `exec` keeps the same stdout. Proposed fix: require a test for the `--from-answer`/rerun handoff (the stub run creating the `rerun` file) that is bounded the same way, or drop the escape clause and say why one test through the final-exit path is enough if the fix covers both sites by construction.
3. Acceptance criteria 3 - "no renewer process or its sleep child remains running for that run, or none holds an inherited stdout or stderr" - is either/or with no observable check. Proposed fix: say how it is confirmed. The bounded pipe test from (1) proves the stdio part. If the process-gone part is wanted, require a test that the renewer's PID/children are gone after exit. Otherwise state that the stdio criterion is the pass condition and delete the process clause.

## Notes

- The design choice (detach stdio versus kill the sleep child) is left to the implementer. That is fine since both satisfy the bounded pipe test.
- `DriveLoopTest.drive` reads `log` as the last line of the captured output. Switching to `capture_output=True` needs that to read `done.stdout`/`stderr` merged (`stderr=subprocess.STDOUT`); the ticket need not say so.
- Test cases that run the loop with `CODE_FACTORY_DRIVE_MAX`/failure paths all go through the EXIT trap, so one kill-site is covered by the existing table once `drive` uses a pipe. The handoff site needs its own case, as in gap 2.
