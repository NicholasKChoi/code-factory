# ENG-214 docs report 4 (rework 1)

- Ticket: ENG-214; branch: eng-214-doc-escape-pipe-in-state-tables; tip: 644dba13e39007f72e162d5750806ca25bd8df7b
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-214-doc-escape-pipe-in-state-tables
- Own-commit check skipped: the checkout held no origin/<branch> ref; tip unchanged by the sync.

## Docs touched

- templates/MILESTONES.md: second sentence of the escape paragraph replaced per the Rework 1 item (ticked in the ticket).

## Doc claims

- "An unescaped one adds a cell, and `retro-gather.sh`, which reads the table, fails naming the line." True of scripts/mdtable.py `rows` (cell count differs from header, raises TableError "line N has ... cells ... (an unescaped | in a cell?)") and scripts/retro-gather.sh `tables` (line ~636), which turns TableError into Undecided with that message.
- First sentence unchanged.

## Removed claims

- "the scripts that read the table (`decided.sh`, `retro-gather.sh`) fail naming the line": replaced; the ticket names retro-gather.sh as the only reader.

## CONTEXT.md Design docs rows

None.

## Lint, codegen, link check

Not run: one sentence of prose in a template, no links added, no generated docs.

## Out-of-scope findings

None.

## Verdict
verdict: needs_review
tip: 644dba13e39007f72e162d5750806ca25bd8df7b
