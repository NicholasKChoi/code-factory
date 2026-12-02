# ENG-214 docs report

- Ticket: ENG-214
- Branch: eng-214-doc-escape-pipe-in-state-tables
- Tip: 96f02b31a953b18001b44df7d6553bf6bb6d9195
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-214-doc-escape-pipe-in-state-tables

## Docs touched

- templates/TASK-GRAPH.md: escape rule paragraph above the table.
- templates/MILESTONES.md: escape rule under the exit-criteria kinds.
- commands/manage.md: one rule in `## Graph`.

## Doc claims

- "A literal `|` in a cell is written `\|` and read back as `|`." scripts/mdtable.py `split_row` (`.replace("\\|", "|")`).
- "An unescaped `|` adds a cell, and every script that reads the table fails naming the line." scripts/mdtable.py `rows` (strict raises `TableError` with line number); callers catch it in graph.sh, next.sh, pr.sh, decided.sh, merge-message.sh, retro-gather.sh, ticket-lint.py.
- "`graph.sh add` and `set` refuse any value containing `|`, escaped or not, so a title passed to `graph.sh` avoids the character." scripts/graph.sh line 22 (argument loop, `*"|"*`).
- MILESTONES.md: "A literal `|` in a criterion or any other cell is written `\|`. An unescaped one adds a cell, and the scripts that read the table (`decided.sh`, `retro-gather.sh`) fail naming the line." mdtable.py `rows`; decided.sh:94 and retro-gather.sh:337,637 catch `TableError`.
- manage.md: "`graph.sh` refuses a `|` in any value." graph.sh:22. "A row written by hand (ARCHIVE.md, MILESTONES.md, or a repaired TASK-GRAPH.md row) escapes it as `\|`." split_row. "A `TableError` from a script names the file and line to fix." mdtable.py `rows` message uses `where` and the line number.

## Removed claims

None.

## CONTEXT.md Design docs rows

None.

## Checks

- Lint not run: only Markdown changed, and `commands.lint` checks scripts only. Codegen not set.
- Links: none added.
- `git diff --stat`: 3 files, 9 insertions.

## Out-of-scope findings

None.

## Verdict

verdict: needs_review
tip: 96f02b31a953b18001b44df7d6553bf6bb6d9195
