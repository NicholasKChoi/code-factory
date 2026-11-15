# ENG-007 ticket report 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-007-ticket-lint-accept-docs-type.md

Summary: "Make ticket-lint accept `Type: Docs`". Bug, component scripts, Milestone none, Priority high, Risk low (one component, about 5 lines of logic, no adjacent invariant), no dependencies, On merge none. Cause: `TYPES` in `scripts/ticket-lint.py` lacks Docs (reproduced at the base: `Type is 'Docs'; must be exactly Feature, Bug, or Chore`), and the two type messages omit Docs. No test ran the linter, which is why it went unnoticed. Scope: add Docs to `TYPES`, fix the two messages, add a subprocess test, add a CHANGELOG line. Criteria: a valid Docs ticket lints clean (fails at base), an invalid type still errors, messages name all four types, the template still lints clean, and the lint and unit commands pass.

Diagrams: none (single-component, no diagram required).
Open questions: none.
Overlap: none with ENG-001 to ENG-006.
Notes: `git fetch origin` hit a ref-lock error on `origin/code-factory-state` (unrelated; code read from the main checkout's `scripts/` and `templates/`, which matched main). The ticket and the template both pass ticket-lint. Out of scope (stated in the ticket): a Docs-specific Milestone rule, which the linter does not enforce today.
