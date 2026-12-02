# ENG-216 spec-gate (round 4)

Ticket-lint on origin/main: exit 0, two sibling-overlap warnings with ENG-217 (`agents/review.md`, `references/common.md`). Judged: ENG-216 only reads those files and edits one review line on disagreement, and both tickets already depend on ENG-213 and ENG-214, so the overlap is serialized anyway. Not a gap.

Checked and fine: the round-2 gap is fixed (Scope now names `agents/acceptance-test.md` line 60 and `agents/review.md` line 61, both exist and agree with the new rule). Scope sites exist in `agents/ticket.md` (Write bullet at 156, Unverified assumptions bullet at 200, "Check criteria you can run" at 211). Standard risk is right. No rule exception is added. No test asserts `agents/ticket.md` wording. Prose criteria are reviewer-confirmable.

## Notes

- Criteria 2 and 3 require the implementer's report to quote base and changed text. That is a process step, not an observable outcome. Harmless.

## Spec gaps

- Header, Depends on - the field lists ENG-213, ENG-214, but Re-spec 1 says "Depends on stays none" because no ticket touches `agents/ticket.md` and neither dependency's Scope gives a reason; an implementer or the manager cannot tell which is meant, and the field only delays the ticket - fix: set `Depends on` to `none` to match Re-spec 1 (or, if the dependency is wanted, state the reason in Context and correct Re-spec 1). [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 1 owner=0 mechanical=1
