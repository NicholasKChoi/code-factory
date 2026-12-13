# ENG-229 spec gate (round 2)

Ticket lint (`--graph --spec`, origin/main): no errors, no warnings, exit 0.

## Checked and fine

- Scope files and `spec_checks` Acceptance criteria loop exist at origin/main (`review-only` at ticket-lint.py near line 368); `agents/ticket.md` has the "Criteria describe behavior, not today's code" bullet; the test file and `test_review_only_criteria_warn_per_phrasing` exist.
- Existing tests: `tests/acceptance/test_ticket_lint_*.py` contain no criterion text matching the new phrasings, and none pins the full set of warning rules. The ticket's claim holds.
- On merge `none`, Risk standard (no criticalPaths symbol), Unverified assumptions `none`, size, diagrams, open questions: all fine.
- No stale docs: the ticket-lint.py docstring is the only rule list, and it is in Scope.

## Notes

- ENG-194 criterion (line 43, "a sibling that shares a file with the linted ticket") is the real false-positive; confirmed it exists.

## Spec gaps

- Type / Context - Type is Chore, but Scope adds a new warning rule that prints new owner-visible script output, and the Context says "no behavior the owner sees changes". Standalone (Milestone none) ticket that adds new behavior, so a Chore is wrong and the Context sentence is untrue - re-type as Feature (or have the owner confirm a standalone lint rule belongs in a milestone) and drop or correct the Context sentence [owner]
- Scope / criteria 1-3 - the phrasing boundary is left to the implementer: "the issue's regex is a starting point; the implementer adjusts it" and the regex is not in the ticket, while "shares the <noun> with/of" must warn and "shares a file with" (data) must not. An implementer would guess the discriminator (article `the` vs `a`? subject code vs ticket?) - state the rule in Scope (for example the `shares the <noun>` family matches only when the subject is code, a helper or function, and name the exact `shares a file with` case as non-matching), and list the regex or the table of matching phrasings in Scope so the table test in criterion 2 has a source [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 2 owner=1 mechanical=1
