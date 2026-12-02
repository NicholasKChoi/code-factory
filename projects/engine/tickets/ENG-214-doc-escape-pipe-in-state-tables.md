# ENG-214: Document `\|` escaping in the state tables

- **Type**: Docs
- **Component**: templates
- **Milestone**: none
- **Priority**: low
- **Risk**: low
- **Invariants**: State upgrades are never skipped; Rules agree across agents; Plugin paths stay portable; Merging stays gated
- **Unverified assumptions**: none
- **LOC estimate**: 0 (docs only: about 6 lines across three files)
- **Depends on**: ENG-210, ENG-211, ENG-212, ENG-213
- **On merge**: none
- **Source**: BACKLOG.md `(docs)` item, discovery docs 2026-12-01

## Context

`scripts/mdtable.py` `rows` raises `TableError` on a body row whose cell count differs from its header's, and `split_row` reads `\|` as a literal `|` inside a cell. `graph.sh`, `next.sh`, `pr.sh`, `decided.sh`, `merge-message.sh`, `retro-gather.sh`, and `ticket-lint.py` turn that error into a failure exit. No doc tells a writer of a TASK-GRAPH.md, ARCHIVE.md, or MILESTONES.md cell to write `\|`, so an unescaped `|` in a title or criterion stops those scripts.

## Scope

Each doc below gets the missing claim. Each claim is checked against the named code; the implementer writes the wording.

- `templates/TASK-GRAPH.md` (the text above the table), describes `scripts/mdtable.py` `split_row`, `rows`, `TableError` and `scripts/graph.sh` (header contract; the argument check that rejects a value containing `|`). Claims missing: a literal `|` in a cell is written `\|` and read back as `|`; an unescaped `|` makes every reader fail naming the line; `graph.sh add` and `set` refuse any value containing `|`, escaped or not, so a title for `graph.sh` avoids the character.
- `templates/MILESTONES.md` (the exit-criteria table and its guidance), describes `scripts/mdtable.py` `rows` as read by `scripts/decided.sh` and `scripts/retro-gather.sh`. Claim missing: a `|` in a criterion or other cell is written `\|`; an unescaped one breaks the readers.
- `commands/manage.md` `## Graph`, rules list, describes `scripts/graph.sh` (header contract) and `scripts/mdtable.py` `TableError`. Claims missing: `graph.sh` refuses `|` in any value; hand-written rows (ARCHIVE.md, MILESTONES.md, or a repaired TASK-GRAPH.md row) escape it as `\|`; a `TableError` from a script names the file and line to fix.
- The user guide is not edited: it has no section on state tables, so a claim there would be a new section, not a fix.

Search done: `git grep` over `docs/`, `templates/`, `commands/`, `agents/`, `pipelines/`, `references/` for `mdtable`, `TableError`, `\|`, and the state file names finds no statement of the escape rule and none that the change makes untrue. The archive file has no template; it is the `graph.sh archive` output and takes the rule from `templates/TASK-GRAPH.md`.

**Out of scope:** any code change (`mdtable.py`, `graph.sh`), a `graph.sh` change to escape values itself, the user guide, and tests (docs only).

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `templates/TASK-GRAPH.md` states that a literal `|` in a cell is written `\|`, that an unescaped one stops the scripts that read the table, and that `graph.sh` refuses any value containing `|` (review-checked against `scripts/mdtable.py` `split_row` and `scripts/graph.sh`).
- [ ] `templates/MILESTONES.md` states the same escape rule for its tables (review-checked against `scripts/mdtable.py`). (rework 1: the reader named is `retro-gather.sh` only)
- [ ] `commands/manage.md` `## Graph` states that `graph.sh` refuses `|` in a value and that hand-written rows escape it as `\|` (review-checked).
- [ ] Every changed sentence is true of the code at the branch tip.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Rework 1 - 2026-12-01 (review, text)

Source: reports/ENG-214-review-3.md; passed tips: none; bounced tip: 96f02b31a953b18001b44df7d6553bf6bb6d9195

### Required fixes

- [x] templates/MILESTONES.md:15-16 - (text) Replace the second sentence of the added paragraph with: "An unescaped one adds a cell, and `retro-gather.sh`, which reads the table, fails naming the line." Keep the first sentence ("A literal `|` in a criterion or any other cell is written `\|`.") unchanged. Facts to confirm survive: an unescaped `|` adds a cell; the reader fails; the failure names the line.
