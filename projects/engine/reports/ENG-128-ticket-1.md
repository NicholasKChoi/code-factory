# ENG-128 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-128-question-bot-start-unreachable-and-manual.md

Summary: Chore, component scripts, Milestone none, Priority medium, Risk standard, about 70 LOC, no dependencies, On merge none, Source GitHub issue #177.
- `question-bot.sh start` exits 4 with the `systemctl --user restart code-factory-bot.service` command when the unit file exists and the user manager is unreachable. This replaces the exit 1 and the fall-through that started a session-bound second copy.
- A new option on `start` honors `questionBot: manual` from the `PROJECT.md` beside the board: it skips, exits 0, and does not register the board. Without the option, `start` behaves as before.
- New `questionBot: auto|manual` template field, stateVersion 9 to 10, and migration 010.
- `commands/manage.md` Bot files one `kind=handoff` item (or Needs you) on exit 4 or a denial, with no `issue:`.
- `docs/guide.md` and CHANGELOG are updated.
- Tests are on the script (stub `systemctl`, scratch fixture).

Diagrams: none (single component).

Open questions: none.

Notes:
- The manager typed this Chore, but it changes an exit code and adds a config field, so it is owner-visible. Consider retyping to Feature. The ticket Context says so.
- I added the option on `start` because the issue's "skip when manual" lives in manage prose, and CLAUDE.md wants testable logic in scripts. An unconditional skip would block an owner who runs `start` themselves on a manual project. The option name is left to the implementer.
- `drive.md` and `file.md` also call `start` and are left out of scope, so they do not honor `manual`.
- No overlap with open tickets found (ENG-117 touches other `manage.md` sections).
- Lint (`ticket-lint.py --spec`) is clean. No scratch checkout was made.
