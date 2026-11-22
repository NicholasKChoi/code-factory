# ENG-121 ticket report 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-121-ticket-lint-invariants-must-list-every-match.md

Summary: Chore, component scripts, standard risk, about 30 lines, no dependencies. `scripts/ticket-lint.py` `lint` runs its Invariants check for any field value (not only `none`), requires each matching INVARIANTS.md entry's title (case-insensitive) in the field, and reports all missing entries in one run. Scope also covers the script's docstring, the `agents/ticket.md` Lint sentence, new cases in `tests/acceptance/test_ticket_lint_invariants.py`, and a CHANGELOG bullet. The criteria cover: one listed and one omitted entry, two omitted entries both reported, case, the existing non-match cases, line number, template clean.

Diagrams: none (no diagram required).
Open questions: none.
Overlap: none with open tickets. ENG-083 (integrated) added the `none` check this extends.
Note: lint passed with exit 0 on the ticket. The rule is new, so open tickets that list some but not all matching invariants will start erroring when they are next linted; the ticket says they are not edited.
Low-ticket spec-gate items: not applicable (standard risk).
