# ENG-121 spec-gate report 4

**Verdict: READY**

## Checks
- ticket-lint --graph --spec against origin/main: exit 0, no errors or warnings.
- Grounded scope: `scripts/ticket-lint.py` (`lint` block at the `Invariants` check, `read_invariants`, `scope_paths`, `find_invariants`), `agents/ticket.md` line 231 (`Invariants: none` sentence), `agents/spec-gate.md` check 4, `templates/ticket.md`, `tests/acceptance/test_ticket_lint_invariants.py`, `tests/acceptance/test_ticket_lint_spec.py`, `bot/tests/test_ticket_lint.py`, and the header docstring lines 11-13 all exist and match the ticket's description.
- Invariants (the item re-spec 1 fixed): the Paths match over the ticket's Scope paths hits Rules agree across agents, Plugin paths stay portable, Merging stays gated, State upgrades are never skipped, and No owner answer is lost. All five are named in the field, and the lint passes on the ticket itself (criterion 5 holds today and in the end state).
- Existing tests: `test_ticket_lint_spec.py` and the bot test use `Invariants: none` with Scope paths that match no guarded glob. The invariants test's old-rule cases all use `none`, or list the matching entry. None break.
- Stale docs: no other place states the narrower rule. `docs/guide.md` and `commands/manage.md` only name the script. Scope covers the docstring and `agents/ticket.md`.
- Criteria are behavioral and testable. No pinned counts, and no search criteria over code. Risk `standard` is right: the script is not in `criticalPaths`. Open questions: none. On merge: `none`.

## Gaps
none

## Notes
- Substring matching means an entry whose title is a substring of prose in the field passes. The ticket states this as intended, so it is not a gap.
