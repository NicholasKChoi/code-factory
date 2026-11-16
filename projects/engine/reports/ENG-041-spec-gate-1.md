# ENG-041 spec gate 1

Verdict: READY

Checked against origin/main (ENG-039 is integrated there, so the head-moved bullet the ticket cites exists).

- Grounded scope: `commands/manage.md` Stale PR body, the "Equal" bullet (line ~925) and the Open rule (line ~950) exist as described. The retry-failed line is unconditioned today, and the head-moved bullet has the open-rule condition.
- Same-defect search: `retry failed` and `body retry` match only manage.md. The other hits (tech-lead.md:104, manage.md:231, 882, 965) do not imply per-attempt logging, so the doc criterion is satisfiable.
- Criteria are observable prose checks. The search-style criterion covers doc wording only, which is allowed. The CHANGELOG entry is the repo convention.
- No test depends on the change (prompt-only). No REPO.md field or state format changes, so no migration. Open questions: none. Risk standard is fine: no criticalPaths entry applies. On merge: none. Unverified assumptions: none is right, since there is no external service.
- No overlap with another open ticket.

Notes (non-blocking):
- The "one stated once-per-file condition" is keyed per line kind (open retry-failed line vs open head-moved line). The Open rule already treats both kinds the same. The implementer should phrase it as "no open stale-body line of that kind for that PR and file", or accept either kind. The ticket's no-mixing argument makes the two readings equivalent.
- The third criterion's "new failure after a closure" on the same file cannot occur, because closure deletes the file. Only the new-file case is real. The wording is harmless.
