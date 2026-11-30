# ENG-195 ticket report 7 (re-spec 3)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-195-retro-due-check.md

Folded in the spec-gate gap (report 6):
- `retro-gather.sh handoff` now deletes the item via `board.py delete` itself, only on `clear` (line says `... deleted`, printed after the delete succeeded). Every `keep` and every exit 1 (including a failed delete) leaves QUESTIONS.md byte-identical. New criterion tests the board file: item absent after clear, others and `next:` untouched, unchanged after each keep case and each exit 1.
- Manager prose has no delete rule: it calls `handoff` and "a non-zero exit stops the pass". The `trigger` contract (non-zero, no `retro:` line when undecided) is named as the tested basis, with a criterion pointing at the existing undecided-trigger test.
- Migration number: Scope notes the dependency on ENG-180 (branch adds 013; main already has 013 and 014), so number from main at implement time (015+), never 013.
- Re-spec 3 section appended; changed text tagged `(respec 3)`.

Lint: no errors; sibling-overlap warnings only (ENG-184 to 187, 193, 197, 198: different paragraphs, parallel-safe, later one rebases; only hard collision is the migration number/stateVersion, covered by the renumber rule). LOC estimate unchanged (315; delete call is a few lines inside the ~30 for `handoff`). Diagrams unchanged. Open questions: 0.

verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-195-retro-due-check.md
risk: high
questions: 0
