# ENG-154 spec gate 8

Base: origin/main (fetched). Ticket: tickets/ENG-154-drive-loop-runs-pass-driver.md (Re-spec 2).

Checks run:
- `ticket-lint.py` with the graph against origin/main: exit 0, no errors or warnings.
- origin/main has `migrations/011-design-questions.sh` as the highest migration, and `templates/REPO.md` has `stateVersion: 11`. So 012 and stateVersion 12 are the right next numbers.
- `design/M4.md` (lines 42 and 162) names migration 012 and stateVersion 12, which matches the ticket.
- Re-spec 2 only corrects the migration number. The other items were passed by earlier gates (spec-gate 2 to 4), and nothing in the ticket changed behavior since.

## Notes
- `plans/M4.md` outline E (line 33) still says migration `011-pass-driver.md`, `stateVersion` 11 and `CHANGELOG.md`. The plan is stale against the design and the ticket. It is not blocking, because the ticket and design agree.

## Verdict
verdict: READY
