# ENG-214 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-214-doc-escape-pipe-in-state-tables.md

Summary: Docs ticket "Document `\|` escaping in the state tables", component templates, Risk low, about 6 doc lines, no dependencies. It covers three docs and states the missing claims for each, checked against `scripts/mdtable.py` (`split_row`, `rows`, `TableError`) and `scripts/graph.sh`:
- `templates/TASK-GRAPH.md`
- `templates/MILESTONES.md`
- `commands/manage.md` `## Graph`

Finding beyond the backlog item: `graph.sh` refuses any argument containing `|`, escaped or not. So a title for `graph.sh add` or `set` cannot hold `|`. The `\|` rule applies to hand-written cells (ARCHIVE.md, MILESTONES.md, a repaired TASK-GRAPH.md row). The ticket says both.

`docs/guide.md` is deliberately not edited. It has no state-table section, so a claim there would be a new section. It is also a `hubFiles` entry, and ENG-211 and ENG-210 may edit it.

Diagrams: none (the one-line "no diagram required" sentence).
Open questions: none.

Lint: no errors. Two `sibling-overlap` warnings stand, for ENG-211 and ENG-212 on `commands/manage.md`. That file is a `hubFiles` entry, so ticket-deps skips it and the rebase agent resolves the conflicts. The edit is one bullet in the Graph rules, which is a different section from any change the siblings should make. I set no `Depends on`.

Lint-driven edits: I added the invariant "Merging stays gated" (it guards `scripts/**`). I reworded two spots so no `ARCHIVE.md` or `docs/guide.md` path appears as a Scope path.

Docs-agent notes: Scope names no replacement wording. Criteria are review-checked, since no test runs docs text.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-214-doc-escape-pipe-in-state-tables.md
risk: low
questions: 0
