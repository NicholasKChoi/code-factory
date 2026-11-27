# ENG-165 spec-gate report 2

Verdict: READY

ticket-lint (--graph, --spec, origin/main) printed no errors or warnings.

Checks run against origin/main:
- agents/ticket.md Write: the `Type` and `Milestone` bullet holds the Chore sentence (lines 95-100) and the existing "report it instead of writing it" path for an oversized standalone ticket. Grounded.
- agents/spec-gate.md Check item 13 "Correct as written" exists. Grounded.
- agents/review.md line 117 Chore bullet matches the ticket's description of what makes a change not a Chore.
- INVARIANTS.md has no Chore entry. The listed invariants fit prompt-prose edits.
- Item 17: the ticket adds no exception clause against an existing rule, so it needs no search of other statements.
- Item 11: the Chore rule appears in review.md, templates/ticket.md, manage.md and the pipelines. None states what the author does on a mismatch, so none is stale.
- Risk standard: no criticalPaths file is touched.
- Size: about 12 lines.
- Open questions: none.
- On merge: none. Correct.

Notes (non-blocking):
- Scope says "item 13 is a candidate" for the spec-gate clause. The implementer picks the item. This is fine, but naming item 13 would avoid a guess.
- The manager's handling of a ticket agent's Type-mismatch report is out of scope. The existing "report instead of writing" path for an oversized standalone ticket suggests it already copes. Confirm once during implementation.
- Criterion 3 (agreement with review.md) is confirmed by reading. That is acceptable at standard risk, because the ticket is prose only and no test can run it.
