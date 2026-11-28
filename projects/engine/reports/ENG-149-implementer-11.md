# ENG-149 implementer 11 (Rework 2, text)

Branch eng-149-question-bot-only-one-board, tip 807c354159023428d2a8901fffff1902cd15d00b (parent b06a433). Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-149-question-bot-only-one-board

Files touched (all seven Required fixes applied verbatim, boxes in the ticket not edited):
- scripts/question-bot.sh:294 skipped message.
- commands/drive.md, commands/file.md, commands/manage.md: "from the next start without `--only`" wording.
- docs/guide.md: :414, :363 ("but `status`"), :367 ("without `--only`").

Tests: `python3 -m unittest discover -s tests/acceptance -p 'test_question_bot*.py'` ran 44 tests, OK (includes test_question_bot_only.py). commands.lint: exit 0 (shellcheck present). No tests or assertions changed, so no mutation checks.
Doc claims: the seven replacement texts from review-10 finding 1, quoted from it. They are true per question-bot.sh:56-67 (stop starts nothing) and :95-96.
Codegen/build: none set. Ticket Type unchanged.
Status: needs_review
