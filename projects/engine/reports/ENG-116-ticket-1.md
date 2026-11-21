# ENG-116 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-116-bug-tickets-link-docs.md

Summary: Chore, component pipelines, about 45 LOC, no dependencies, Risk standard. A Bug ticket's Context ends with a `Docs:` line linking the doc section(s) covering the broken feature, or `none` plus the docs item filed. Touches `templates/ticket.md`, `agents/ticket.md`, `scripts/ticket-lint.py` (new warning for a missing or empty `Docs:` line on a Bug; with `--spec` an error for a doc path not at the ref), a lint test, CHANGELOG. The ticket agent cannot edit BACKLOG, so for the no-doc case it reports a proposed docs item for the manager to file.

Decisions to check: missing line is a warning, not an error, because 44 existing Bug tickets lack it. Type is Chore as instructed, though the lint rule is new tooling behavior; Scope says it changes nothing product-visible.

Diagrams: none. Open questions: none. Overlap: none with ENG-114/115 (bot files). No migration (templates/ticket.md is not copied into any state dir; the Invariants field says so).
Lint: clean (rc=0) after listing the adjacent invariant.
