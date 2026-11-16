# ENG-037 ticket report 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-037-bug-prose-only-regression-substitute.md

Summary: Chore, component templates, risk low, ~25 lines of prose, no dependencies. Defines one rule for a Bug fixed in prompt prose only. The base-failing regression test is replaced by a base reading: the criterion names a scenario the base prose gets wrong, the implementer records the base and changed prose for it, and review checks that record. The rule is stated in templates/ticket.md, agents/ticket.md, agents/implementer.md, and agents/review.md, plus a CHANGELOG entry and a doc search for "every Bug needs a base-failing test". Bugs with runnable code keep the regression test.

Diagrams: none (single component).
Open questions: none.
Overlap: none found. The only regression-test statements at origin/main are in agents/ticket.md, agents/implementer.md, agents/review.md, and a CHANGELOG line.
Lint: ticket-lint.py passed. No scratch checkout was made.
