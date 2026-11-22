# ENG-140 implementer report 5

Ticket ENG-140, branch eng-140-drive-file-respect-question-bot-manual, tip cc858c771f11be618d020ff13ccbfbefdfbb5acb (base origin/main 3af2768828f284ee0a7f57cded96bd54334e35f6; ENG-128 is already in origin/main).
Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-140-drive-file-respect-question-bot-manual

## Files touched
- commands/drive.md: exit 4 branch passes `--respect-manual`; skip vs start vs failure replies.
- commands/file.md: same, keeps "the item is filed" in the skip reply.
- docs/guide.md: step 3 and the file/drive paragraph state a manual project starts no bot.
- templates/PROJECT.md: `questionBot` comment covers manager, file, and drive.
- migrations/010-question-bot-mode.sh: FIELD comment text updated to match the template (see below).
- CHANGELOG.md: Unreleased entry.

## Prose-only Bug record
Base prose (origin/main 3af2768, commands/drive.md lines 41-42): "run once `bash ${CLAUDE_PLUGIN_ROOT}/scripts/question-bot.sh start "$PROJECT_DIR/QUESTIONS.md"`. On success say the bot starts the drive." commands/file.md base (same SHA): same call, "On success say the item is filed and the bot starts the drive." Both start the bot with no option on a manual project and claim it starts.
Changed prose (drive.md): `question-bot.sh start --respect-manual "$PROJECT_DIR/QUESTIONS.md"`. On exit 0 with a stdout line starting `skipped:`, nothing started: the project's `questionBot: manual` leaves starting the bot to the owner. Say so and that the drive request waits for the owner's bot, and do not show the `control.py` stdout... On any other exit 0 say the bot starts the drive. On a non-zero exit show its message, then stdout...
Changed prose (file.md): same, skip reply "Say the item is filed and the drive request waits for the owner's bot", no `control.py` stdout; other exit 0 "say the item is filed and the bot starts the drive"; non-zero keeps failure handling. The `QUESTIONS.md`-absent case is unchanged in both.
The `skipped:` prefix matches scripts/question-bot.sh start (`echo "skipped: ... sets questionBot: manual, so the owner runs the bot"`).

## Search (criterion 3 paths)
Other `question-bot.sh start` mentions: commands/upgrade.md and commands/init.md name it only for permission rules; manage.md already passes the option (out of scope). docs/guide.md lines 140/165 describe the script as starting the bot generally (architecture table, not a per-mode claim); left. templates/PROJECT.md comment fixed. No other agent-run start call without the option.

## Pre-existing test dependency (not an assertion change)
tests/acceptance/test_question_bot_mode_migration.py compares the migration 010 inserted comment to the template lines. Rewording the template broke 4 subtests, so I updated the comment text in migrations/010-question-bot-mode.sh to match; the test file is untouched. The change only affects the comment inserted on a future run of migration 010; no field changed, so no new migration and no stateVersion bump.

## Tests and checks
- Prose-only; no unit tests or mutation checks added (no spec file added or edited, no mutate scratch created).
- `python3 -m unittest discover -s bot/tests`: 114 ran, OK (37 skipped, no discord.py).
- `python3 -m unittest discover -s tests/acceptance -p "test_question*"`: 21 ran. First run 4 failures (migration comment drift, above); after the migration edit, OK.
- `bash -n` on scripts and migrations, shellcheck -S warning: clean. Build/codegen: not set. I did not run the full acceptance suite (acceptance-test's).
- Invariants: `${CLAUDE_PLUGIN_ROOT}` kept; no `gh pr` call added; rules agree across drive/file/guide/template; no field change.

## Unverified assumptions added
none

## Out-of-scope findings
None.

## Status
needs_review
