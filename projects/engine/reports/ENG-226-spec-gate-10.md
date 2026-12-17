# ENG-226 spec gate (re-spec 3)

## Checks

- Lint: no errors. The `sibling-overlap` warnings (ENG-227, 228, 237) are on shared docs and scripts; ENG-226 touches `bot/` and `docs/guide.md` rows and the others do not change the same lines, so they can run in parallel. The `review-only` warning is on the guide criterion, which is doc text no test can run, so reviewer confirmation is allowed.
- Grounding: the `end_of` rule in `scripts/drive-end.py` (a log with no `ended` line reads `running` while any project drive lock is live) matches the ticket's superseded-log premise. `scripts/drive-loop.sh` names logs `drive-<stamp>.md` and `drive-<stamp>_NN.md`, and the `_NN` form sorts after the plain name. The guide sentence "It stays silent when" exists on the branch tip. The two `docs/guide.md` table rows exist at origin/main.
- Design: `design/M5.md` now holds the sticky `interrupted` rule (steps 1 and 2), the superseded-log rule, the record shape with `interrupted`, and the two new Behavior rows (lines 113-117, 216-217). It matches the ticket.
- Criteria: the new criterion states the repost, superseded, and newest-log cases as observable post counts. The earlier criteria were not weakened.
- Rule exceptions: the superseded-log "unless" clause is bot-only and is listed in the docstring and guide Scope. It adds no exception to a rule stated elsewhere.
- Risk `high` is right. The new hotspot (a repost to the owner, or a lost crash notice) has a failing-test criterion.
- Open questions: none. Size is about 260 lines.

## Notes

- The accepted loss (a crash followed by a newer drive before any sweep reads it) is recorded in the ticket and the design.

## Verdict
verdict: READY
