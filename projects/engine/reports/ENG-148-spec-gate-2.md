# ENG-148 spec gate 2

Verdict: READY

ticket-lint printed no errors or warnings. Read at origin/main.

## Checks
- Grounding: `run_claude` (drive-loop.sh:174) has exactly two callers, the discovery session (line 382, with `8>&-`) and the pass (line 436). fd 9 is opened at line 105 and closed at line 533 before the re-exec. The header sentence at line 52 matches the ticket's quote. Existing `linger` step (test_drive_loop.py:73) and `dlock_fds` (line 24) exist.
- Criteria are observable. The existing `YieldTest.assert_lock_free` checks the lock.sh lease, not the `drive-<key>.lock` flock, so it does not already cover this and the new test can fail at the base.
- No stale docs: docs/guide.md "Manager locks" says only that drive-loop.sh holds the lock across its passes, which stays true.
- Risk standard is fine: no `gh pr` call, no criticalPaths entry. No open questions, no contract or dependency issues, no rule exceptions added.

## Notes (non-blocking)
- The `linger` step is `sleep 3` and does not report its pid. Criterion 3 (process alive when the lock is checked) needs the stub to expose the pid, or the test to check `/proc` for a live `sleep`. The implementer can extend the stub, which is in the test file in Scope.
- The 3 s linger window is tight for a loop run. The test should take the flock check promptly after the loop exits, or lengthen the sleep in the new case only.
- Context says the loop's other children are short-lived. The startup `"$claude" plugin list --json` (drive-loop.sh:155) is also a claude child holding fd 9. It exits before the loop ends, so it is not a gap. The ticket could name it for completeness.
