# ENG-246 ticket report (4): Re-spec 2

Ticket: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-246-state-py-shared-state-reader.md`

## Summary

ENG-246, "Add scripts/state.py, one reader of the graph, checkpoint, and run logs" (component scripts, M6, risk standard, about 130 business-logic lines, no dependencies). This re-spec handles the one `[mechanical]` gap in `reports/ENG-246-spec-gate-3.md`. As the gap's tag allows, I applied its stated fix and ran the pattern search without re-exploring the code. I did read `next.py` `graph_rows` and `mdtable.rows` at origin/main so the rule could be stated exactly.

- **Scope `graph`** now states today's rule. `cols` is the header of the first table whose first cell is `id`. Rows come from every table whose header equals `cols`, and must have a non-empty `id`. A table with an `id` column but a different header is dropped. A malformed row in any table with an `id` column raises `mdtable.TableError`, even when that table's header differs from `cols`. Scope rules out `first=True` because it would change both of those behaviors.
- **Criterion 1, tagged `(respec 2)`**, covers four cases:
  - a different-header table's rows are not returned;
  - a same-header later table's rows are returned;
  - a malformed row in either table raises;
  - a missing file gives `([], [])`.
- **The other nine criteria** are unchanged.
- **Pattern search:** I searched the ENG-24x and ENG-25x tickets and `design/M6.md` for the same wording ("id-headed", "first id table"). It appears only in this ticket's Scope and criterion 1, and both are fixed. The design row for `graph` ("the id table ... via `mdtable.rows(strict=True)`") does not conflict with the corrected rule.
- **Criterion check:** the criterion runs no search. It holds at the base only in the sense that `state.py` does not exist there, and the rule it states matches `next.py` `graph_rows` at origin/main.

Self-check of spec-gate items: skipped. The ticket is `standard`, so spec-gate runs it.

Diagrams: none. The ticket keeps its "no diagram required" line.

Open questions: none.

## Lint

`ticket-lint.py --graph ... --spec /home/choin/git/code-factory origin/main <ticket>` gives 0 errors and 5 sibling-overlap warnings. All 5 stand, for the reasons spec-gate 3 also gave:

- **ENG-248** (`bot/board.py`, `scripts/driver-handoff.py`, `tests/acceptance/test_allow_coverage.py`): ENG-248 edits only `commands/manage.md` prose. ENG-246 names these files as context and edits none of them.
- **ENG-249** (`scripts/next.py`, `test_allow_coverage.py`): ENG-249 edits `commands/manage.md` prose and only reads `next.py`'s docstring (`RULES`). ENG-246 changes `next.py`'s call sites and leaves its docstring and `RULES` alone.

No file is edited by both tickets, so they can run in parallel.

## Overlap

None beyond the warnings above.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-246-state-py-shared-state-reader.md
risk: standard
questions: 0
