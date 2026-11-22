# ENG-130 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-130-board-questions-link-code-permalinks.md

Summary: "Link repo code in research board items as GitHub permalinks". Chore, component agents, Milestone none, Priority medium, Risk standard, about 12 lines of prose, no dependencies, On merge none. Scope: the Board item section of agents/research.md gets a rule that a cited line or range of a code-repo file is written as a bare URL https://<host>/<repo>/blob/<full sha>/<path>#L<line> (host and repo from REPO.md, sha the commit the agent read); unpushed-branch code and state-dir files stay plain path:line; the report's Sources (research.md lines 39 and 58) keep plain path:line; a permalink is a pointer only, so the item stays answerable without opening it. Plus a CHANGELOG entry. templates/QUESTIONS.md is deliberately not edited (it needs a migration).

Diagrams: none (single-component).
Open questions: none.
Overlap: none.
Lint: ticket-lint with --graph and --spec passes, no errors or warnings.

Notes for the manager:
- A Chore is meant to change nothing the owner sees, but this changes the link form in board items. The ticket says the owner-visible change is limited to that. Retype it as Feature if you prefer.
- No test is possible: CLAUDE.md bars wording tests and the change is prose only. Criteria rely on review tracing a sample.
- Standard risk, so spec-gate runs; the low-ticket self-check was not applied.
- Lines 39 and 58 were read at origin/main; the ticket names sections, not line numbers.
