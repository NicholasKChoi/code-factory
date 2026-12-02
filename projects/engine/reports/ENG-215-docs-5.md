# ENG-215 docs report 5 (Rework 1)

- Ticket: ENG-215; branch: eng-215-document-state-dir-gitignore; tip: e04cde41548253aaba75a31e855808d4a0a865cc
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-215-document-state-dir-gitignore
- Pre-call tip 4d6d6a4; the checkout had no `origin/<branch>` ref, so the own-commit check was skipped.

## Docs touched

- `docs/guide.md` (Layers): the scratch-files sentence now names the checkout-dir fallback.

## Doc claims

- "An agent never writes scratch files under the state dir outside `worktreeRoot`: it uses its scratchpad; with none, a dir in its own checkout, or a temp directory when it has no checkout either, so the state commit does not pick them up." Matches `references/common.md` Shell commands scratch bullet (scratchpad; else a dir in the checkout; else a dir under `$TMPDIR`/`/tmp` with no checkout). The text is the ticket's exact wording, re-wrapped to the file's line width.

## Removed claims

- "or a temp directory when it has none": it omitted the checkout-dir step in `references/common.md`.

## CONTEXT.md Design docs rows

None.

## Checks

- `commands.lint` checks scripts and Python only, not docs; not run.
- No codegen. No links added.
- Ticket Rework 1 checklist item ticked.

## Out-of-scope findings

None.

## Verdict
verdict: needs_review
tip: e04cde41548253aaba75a31e855808d4a0a865cc
