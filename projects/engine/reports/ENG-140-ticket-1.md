# ENG-140 ticket report (1)

Ticket: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-140-drive-and-file-respect-question-bot-manual.md`

Summary: "drive and file honor questionBot: manual when they start the bot". Bug, component commands, Milestone none, Priority low, Risk standard (adjacent invariants), about 20 lines of prose, Depends on ENG-128. Read at the ENG-128 branch tip (origin 3559149). The fix is prose only: `commands/drive.md` and `commands/file.md` pass `--respect-manual` in their exit-4 branch and treat the skip as success. It also fixes `docs/guide.md` (file/drive paragraph), the `templates/PROJECT.md` `questionBot` comment, and adds a CHANGELOG entry. The criteria use the prose-only form (a concrete manual-project scenario plus a base/changed prose record), keep the auto and failure replies unchanged, and add a doc-wording check.

Diagrams: none. Open questions: none. Overlap: none with open tickets other than the ENG-128 dependency. The ticket is small and needs no design.
Lint: `ticket-lint.py` passes with `--spec`. Checks run: none beyond lint (no criterion names a runnable command). No scratch checkout was made.
