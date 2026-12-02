# Tech-lead report: batch ENG-218-ENG-218

Decision: no blockers, no untested hotspots. Opened the draft PR.

## PR

- https://github.com/NicholasKChoi/code-factory/pull/307, base main, new, head b33d2dbf8f333695867978812b9c5b2384f55996

## Merge risk
**low** - a revert fully undoes it; it touches no public surface and no `criticalPaths` symbol, and two acceptance tests pin the lost-lock behavior.

## Review focus
No hotspots: a small change in one function of a non-critical script; the lost-lock path, the record ordering, and the `--only` record are each pinned by the new acceptance tests.

## Reviewed
Range origin/main...eng-218-start-checks-bot-lock: scripts/question-bot.sh (+14/-3), tests/acceptance/test_question_bot_stale.py (+63). Checked invariants (Merging stays gated: no PR path touched), irreversibility, security: none found.

## Notes (non-blocking)
- The handshake wait in `start` times out after 10s and then reports the lock as lost. A wrapper starting slower than that gives a false failure. No producer cited, and the timeout path has no test.

## Verdict
verdict: OPENED
pr: ENG-218 307 b33d2dbf8f333695867978812b9c5b2384f55996 new
