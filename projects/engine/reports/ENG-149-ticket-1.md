# ENG-149 ticket report

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-149-question-bot-only-one-board.md
Branch: eng-149-question-bot-only-one-board

Chore, component scripts, standalone, risk standard, ~40 LOC, no dependencies. `bot/run.py` already serves the board paths it is given, so the change is `scripts/question-bot.sh` only: `start [--respect-manual] [--only] <board>` serves just that board, leaves the registry untouched, includes the served set in the restart signature, and refuses (exit 1, names `uninstall-service`) when the systemd unit is installed, because the unit runs the registry-wide `run`. Docs: header usage text, `docs/guide.md`, CHANGELOG. A new acceptance file `test_question_bot_only.py` covers the cases. The criteria cover board selection, registry untouched, replace and restore, `--respect-manual`, usage errors, the service refusal, and unchanged behavior without the flag.

Diagrams: none (single component). Lint (`ticket-lint.py --spec`) printed no errors or warnings. The ticket is `standard`, so spec-gate runs the checklist.

Open questions: none. Design choices made by me:
- `--only` does not register the board.
- The service case is refused, not supported.
- A later plain `start` from any project reverts to every registered board.

Out of scope, noted in the ticket: `status` still lists the registry during an `--only` run.

Overlap with open tickets: none found.
