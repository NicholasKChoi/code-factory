# ENG-229 ticket report 3 (re-spec)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-229-lint-structure-claim-warning.md

Summary: Re-specced "Warn on a criterion that asserts how code is organized" (component scripts, about 35 LOC, no dependencies, Risk standard).

- Owner answer Q203 (A): the ticket is retyped from Chore to Bug (standalone, Milestone none). Context no longer says "no behavior the owner sees changes". It now gives the cause: `spec_checks` in `scripts/ticket-lint.py` has no rule for structure phrasings, and the tests pinned only the existing rules. It also ends with a `Docs:` line naming the `scripts/ticket-lint.py` module docstring, the only list of lint rules. `docs/guide.md` names the script but lists no rule, so `Docs: none` and a proposed docs item do not apply.
- Mechanical gap: Scope now has a pattern table, one row per phrasing family. The `shares the X` row matches only when the thing shared is a code noun. `shares a file with` (data) is the named non-match. Criteria 2 and 3 name the table rows and the test that fails if the `shares the X` row matches the data phrasing.
- Added a `## Re-spec 1` section. Criteria 2 and 3 are not tagged `(respec 1)`, since they are still the same criteria.

Diagrams: none (single-component change). Open questions: none. Overlap with other tickets: none found.

Type change: the launch Type was Chore and the written Type is Bug. The Scope change that forced it is the new warning, which is owner-visible lint output. The owner chose to treat the missing warning as a lint defect.

Lint: `ticket-lint.py --graph --spec` printed no errors or warnings and exited 0.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-229-lint-structure-claim-warning.md
risk: standard
questions: 0
