# ENG-216 spec-gate (round 7)

Ticket-lint on origin/main: no errors, two sibling-overlap warnings with ENG-217 (`agents/review.md`, `references/common.md`). Not a gap: ENG-216 only reads those files and edits at most one review line on disagreement, and both tickets depend on ENG-213 and ENG-214, so they run serialized.

Round-4 gap is closed: Depends on is ENG-213, ENG-214, and Re-spec 1 now states the reason (wait for their `agents/` edits rather than overlap).

Checked: Scope sites exist in `agents/ticket.md` at origin/main (Write bullet "Acceptance criteria are observable and testable" at 156, Unverified assumptions bullet at 200, "Check criteria you can run" at 211). `agents/acceptance-test.md` line 60 and `agents/review.md` line 61 exist and agree with the new rule. Standard risk fits (prose only, no criticalPaths). No rule exception clause is added. No test asserts `agents/ticket.md` wording. Prose criteria are reviewer-confirmable.

## Notes

- Criteria 2 and 3 require the implementer's report to quote base and changed text. That is a process step, not an observable outcome. Harmless.

## Verdict
verdict: READY
