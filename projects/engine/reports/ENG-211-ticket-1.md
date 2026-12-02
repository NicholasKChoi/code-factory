# ENG-211 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-211-question-bot-bot-tree-mismatch.md

Summary: Bug, component scripts, Risk standard, about 25 LOC, no dependencies, GitHub issue #293 in Source. The `HEAD:bot` signature is intended: a `bot/` commit should restart the bot. The defect is the refusal branch in `question-bot.sh` `start`. When the unit is installed but not enabled and a mismatched bot runs, the script exits 1 with a "restart" hint. The manager logs a fresh `issue:` each pass and files a restart handoff that never ends the loop. The ticket asks for a `needs-you:` line with `systemctl --user enable --now code-factory-bot.service`, a new distinct exit code (the issue suggests 5), and the inside-the-unit case left at exit 1. It also covers a `commands/manage.md` Bot-step rule (command under Needs you, no `issue:`, Handoffs dedup) and the `docs/guide.md` systemd paragraph. Four acceptance-test criteria each fail at the base, and two review-checked prose criteria cover the manage.md and guide.md text. Existing tests that pin the old exit 1 for the not-enabled case get the new expectation.

Diagrams: none (single component).
Open questions: none.
Overlap: none with ENG-210 (no shared file). Lint: no errors or warnings.
Not done: the issue's optional narrower signing of `bot/`, listed as out of scope.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-211-question-bot-bot-tree-mismatch.md
risk: standard
questions: 0
