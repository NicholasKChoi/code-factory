# ENG-013 spec gate 2

**Verdict**: READY

Checked against origin/main. The three gaps from gate 1 are closed.

- Pipe bound: criterion 1 now requires a timeout well under the 20 s renew interval. At the base the renewer's `sleep 20` holds the pipe, so `subprocess.run` raises `TimeoutExpired`. On POSIX `run` kills the child and waits for it, not for EOF, so the failure is clean rather than a hang.
- Handoff: criterion 2 requires a bounded handoff test that first proves the fresh loop ran. The escape clause is gone.
- Process-gone clause: dropped. The bounded pipe capture is the one stdio check.

Other checks:

- Grounding: the renewer subshell, both `kill "$renewer"` sites (EXIT trap and pre-exec block), the `exec bash "${BASH_SOURCE[0]}"` handoff, the `drive` file workaround and its comment, and `TIMEOUT = 60` all exist as described.
- CASES coverage: the failed-pass and pass-cap rows exit through the EXIT trap (status 1, or `n > max`), and the others through the clean-exit block. The ticket's split is right.
- Other tests: no other test or bot code depends on the renewer or its stdio. `bot/run.py` is out of scope.
- Invariants, risk, On merge, unverified assumptions, diagrams and docs are fine. There is a CHANGELOG line under `## Unreleased`.

## Notes (non-blocking)

- Handoff test hazards the implementer must handle:
  - A stand-in that writes the rerun marker after the last pass will also run in the fresh loop, and would hand off forever. It must fire only once.
  - Both loops append to the same `drive-%Y%m%d-%H%M.md` log within a minute, so the log has two `ended` lines. `final_total` asserts exactly one, so the handoff test needs its own assertions rather than reusing it.
  - `drive` takes its log path from the last output line, which is the fresh loop's. That works.
- The "lease still renewed" criterion cannot be exercised by a test under 20 s. The ticket handles this by keeping the existing assertions; a reviewer should check it by reading the diff.
