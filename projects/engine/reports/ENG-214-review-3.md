# ENG-214 review 3

Tip reviewed: 96f02b31a953b18001b44df7d6553bf6bb6d9195 (base main). Docs ticket: diff is 3 files, 9 added lines, no code.

## Blocking findings

1. `templates/MILESTONES.md:15-16` - contract (text) - The added sentence says the scripts that read the table are `decided.sh` and `retro-gather.sh`. `scripts/decided.sh` never reads MILESTONES.md: `milestone_of` (decided.sh:90-99) reads only TASK-GRAPH.md and ARCHIVE.md, and `git grep MILESTONES scripts/decided.sh` has no hit. Only `scripts/retro-gather.sh` reads it (`tables(..., where="MILESTONES.md")`, retro-gather.sh:784, strict, so a malformed row raises Undecided naming `MILESTONES.md: line N`). A doc sentence the code contradicts is blocking. The ticket's Context made the same mistake; the code governs.
   Direction: replace the second sentence with the exact text below. Facts kept: an unescaped `|` adds a cell, the reader fails, and it names the line.
   "An unescaped one adds a cell, and `retro-gather.sh`, which reads the table, fails naming the line."

## Acceptance criteria

1. TASK-GRAPH.md template states `\|` escape, unescaped breaks readers, `graph.sh` refuses any `|` value: pass. `mdtable.split_row` (mdtable.py:29-35) reads `\|` as `|`; `rows` raises TableError naming the line (mdtable.py:63); graph.sh:22 rejects any arg containing `|` for add/set, escaped or not; graph.sh:115 fails on a bad row naming the line. (Minor: retro-gather reads historical revisions with `strict=False`, retro-gather.sh:693, so "every script" is slightly broad for those reads; the current-tree reads fail. Non-blocking.)
2. MILESTONES.md template states the same escape rule: fail, see finding 1 (the escape rule is right; the reader list is wrong).
3. manage.md `## Graph` states graph.sh refuses `|` and hand-written rows escape it: pass. The "TableError names the file and line" claim holds: scripts pass `where=` (decided.sh:93, next.sh:256, retro-gather.sh) and graph.sh prints `FILENAME: line N`.
4. Every changed sentence true of the code: fail, only the MILESTONES.md reader list.
5. No INVARIANTS.md regressions: pass. Docs-only; nothing changes plugin paths or the gating invariants, and the added manage.md text agrees with the templates (rules agree across agents).

## Invariants

State upgrades never skipped (no REPO.md field, state format, or layout change: holds); Rules agree across agents (holds, manage.md and templates state the same rule); Plugin paths portable (no paths added: holds); Merging stays gated (untouched: holds).

## Other checks

- Linter / review bot / UI inspection / mutation record: not applicable (docs-only, no code, no UI; `reviewBot` not consulted since no code or test file changed).
- Type Docs: the diff changes only docs. Pass.
- Conventions: no ticket ids or factory pointers in shipped text; prose matches neighboring text.

## Non-blocking notes

- The retro-gather `strict=False` historical read, noted under criterion 1.

## Coverage

Reviewed `commands/manage.md`, `templates/MILESTONES.md`, `templates/TASK-GRAPH.md` diffs against `scripts/mdtable.py`, `graph.sh`, `decided.sh`, `retro-gather.sh`, `next.sh`, `pr.sh`, `control.py`.

## Required fixes

- [ ] templates/MILESTONES.md:15-16 - (text) Replace the second sentence of the added paragraph with: "An unescaped one adds a cell, and `retro-gather.sh`, which reads the table, fails naming the line." Keep the first sentence ("A literal `|` in a criterion or any other cell is written `\|`.") unchanged. Facts to confirm survive: an unescaped `|` adds a cell; the reader fails; the failure names the line.

## Verdict
verdict: REQUEST_CHANGES
tip: 96f02b31a953b18001b44df7d6553bf6bb6d9195
text-only: yes
