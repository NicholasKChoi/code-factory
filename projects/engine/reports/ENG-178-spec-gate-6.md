# ENG-178 spec-gate report 6

ticket-lint: exit 0, no errors, no warnings. Code read at origin/main (`scripts/drive-loop.sh`, plus the earlier reads of `bot/run.py`, `bot/intake.py`, `lock.sh`, `docs/guide.md`, `RequestLoopTest`). Report 4's one gap is closed: Scope now says the interactive-holder branch prints a line stating the drive is deferred and still names the holder summary, a non-interactive holder keeps today's line, and the first criterion asserts both. The base line quoted ("a manager is already running for <slug>; it routes the answer before it ends: ${held#HELD }") matches `drive-loop.sh` line 149. No test or doc under `tests/`, `bot/tests/`, `docs/`, `scripts/` or `commands/` pins that line, so changing it breaks no existing assertion. Risk high is right (the invariant on owner answers, the order of lock and request). The untested-hotspot item is met: lock-release-before-write ordering, the yield window, the status-read ordering, and the chain each have a test criterion that fails on the named mutation. No dependency, no exception clauses against a repo-wide rule (item 17), no overlapping open ticket, `On merge: none` is correct.

## Notes

- Criterion 2: the flock release (`exec 9>&-`) has no stub hook, so the implementer needs a stubbed command on PATH at the write that checks the flock at that moment. Review should confirm a mutation writing between `lock.sh release` and `exec 9>&-` fails.
- The existing yield-stop acceptance cases in `tests/acceptance/test_drive_loop.py` will now leave a request file; Scope's existing-test rule covers them.

## Verdict
verdict: READY
