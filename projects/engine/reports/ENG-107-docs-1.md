# ENG-107 docs report 1

- Ticket: ENG-107. Branch: eng-107-guide-lean-mode. Tip: 25c75dcce0f0135c82a233acf035e3518bd93603.
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-107-guide-lean-mode

## Docs touched
- docs/guide.md: lean mention in "Spend where the risk is"; `pick: wait` sentence and a new lean paragraph in the drive section.

## Doc claims
- "A `lean` pass ... works only on `low` risk tickets and only on steps whose resolved model is sonnet or haiku; it never lowers a model, and the rest waits for a full pass." Source: commands/manage.md `## Lean` first paragraph.
- "When `scripts/next.sh` prints `pick: wait` (only your answers can move the project), the loop ends before the pass and starts no claude session, so an idle start costs nothing." Source: scripts/drive-loop.sh header (last sentence); scripts/next.sh header (`wait`).
- "add `--lean` ..., so each pass runs as `drive once lean`." Source: scripts/drive-loop.sh header (`--lean`).
- "A trailing `lean` also works on `manage next`, `run`, and `drive`." Source: commands/manage.md argument-hint and line 15.
- "A lean pass defers milestone records, RCAs, and `(debug)` items (so no designer, planner, debugger, or retro runs), and `standard` and `high` rows and tickets." Source: manage.md Lean (Picks, Rows, Tickets); next.sh header (`lean`).
- "It lists each deferral under Needs you as Deferred (lean)." Source: manage.md Lean, Report.
- "A lean drive ends as drained when nothing a lean pass can do remains." Source: manage.md Lean, Picks (`drained` ends the pass as Drained; terminal in a `drive`); next.sh header.
- The pointer "see Answering questions from Discord, below" names the section that holds the drive paragraph (guide.md headings).

## Removed claims
None. The "until one changes nothing" sentence is kept and qualified by the `pick: wait` sentence right after it.

## CONTEXT.md Design docs rows
None.

## Checks
- Lint: commands.lint does not check docs; not run. Codegen: empty. No relative links added.
- Only docs/guide.md changed (git diff --stat).

## Out-of-scope findings
None.

## Status
needs_review
