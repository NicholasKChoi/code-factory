# ENG-163 ticket report 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-163-ticket-lint-review-only-criteria.md

Summary: Chore, component scripts, Risk standard, about 25 LOC, no dependencies. Adds a `review-only` warning to `scripts/ticket-lint.py` `spec_checks` (spec-only, exit code unchanged), a test case in `tests/acceptance/test_ticket_lint_spec.py`, one narrow bullet in `agents/ticket.md` Write, and a CHANGELOG entry. Criteria cover the matching phrasings, the non-matching review mention, the no-`--spec` case, and the existing warnings staying intact.

Diagrams: none (one-line sentence).
Open questions: none.
Overlap: none. `agents/spec-gate.md` is left to ENG-165, and the ticket-agent edit is one bullet.
Notes: the discovery report path was absent, so the GitHub issue #216 body was the source. The lint (`--graph`, `--spec`) exits 0 clean. The ticket's own criteria do not match the new pattern.
