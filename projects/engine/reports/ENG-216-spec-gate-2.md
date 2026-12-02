# ENG-216 spec-gate (round 2)

Ticket-lint on origin/main: exit 0, no errors or warnings. Read `agents/ticket.md` at origin/main (Write bullets, "Check criteria you can run"), searched `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `tests/` for visual-state statements.

Checked and fine: scope sites exist (the "Acceptance criteria are observable and testable" bullet at line 156, the Unverified assumptions bullet at line 200, "Check criteria you can run" at line 211); standard risk is right (`agents/ticket.md` is not a criticalPath, no strongModelTrigger); no rule exception is added; no test asserts `agents/ticket.md` wording (only `tests/acceptance/test_ticket_lint_invariants.py` reads `templates/ticket.md`); prose criteria are reviewer-confirmable under item 2.

## Notes

- Depends on ENG-213 and ENG-214: neither ticket's Scope touches `agents/ticket.md`, and the Context gives no reason for the dependency. It only delays this ticket. Drop it or state why it is needed.
- Criteria 2 and 3 require "the implementer's report quotes the base sentence"; that is a process step, not an observable outcome of the change. The changed prose is what review confirms. Harmless.

## Spec gaps

- Scope, Statements elsewhere - claims `agents/spec-gate.md` already states the matching test-side visual-state rule, but `agents/spec-gate.md` has no such statement (grep for visual, computed style, rendered, hidden finds only its Chore-rendered-output line at item 13, which is unrelated). The matching statements in `agents/` are `agents/acceptance-test.md` line 60 ("a criterion that names a visual state asserts it as rendered") and `agents/review.md` line 61 ("compares the computed styles of states the ticket distinguishes"); the only `references/` statement is `references/common.md` Tests lines 196-198. An implementer told spec-gate holds one would search for it or add one, which Out of scope forbids - fix: replace the spec-gate claim with `agents/acceptance-test.md` and `agents/review.md` as the existing statements to check for agreement, and say they need no edit unless they disagree with the new rule. [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 1 owner=0 mechanical=1
