# ENG-079 ticket author report

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-079-question-bot-restart-on-bot-change.md

Bug, scripts, standalone, about 5 LOC, Depends on none, Risk standard, Priority medium. Adds the `bot/` tree hash (`git -C "$root" rev-parse -q HEAD:bot`, empty fallback) to `sig` in `boards_list` in scripts/question-bot.sh. No pull in question-bot.sh. Criteria: the RCA failing test (tests/acceptance/test_question_bot_stale.py) fails at base and passes after; no restart when nothing changed; no restart for a non-`bot/` commit; a non-git root still works; no fetch or pull; docs fixed (docs/guide.md, commands/manage.md Bot bullet); lint.

Diagrams: none (no-diagram sentence). Open questions: none. Overlap: ENG-078's reconcile handoff text noted as optional follow-up only. The ticket-lint run printed no errors. No scratch checkout was made.

Note: the ticket tells the implementer to check the script's `set -e`/`pipefail` options, since I did not confirm them (the grep of the first lines showed none).
