# ENG-059 ticket report 1

File: $PROJECT_DIR/tickets/ENG-059-bot-start-drive-at-boot.md (lint clean).

Summary: Chore, component bot, standalone, Risk standard, about 25 LOC, no dependencies, On merge none. On bot start, `bot/run.py` starts one drive (`start_drive`, `--from-answer`) per served project with `driveOnAnswer`, inside the `on_ready` reconnect guard. This is per project, not per repo, so `discovery_projects` is not reused. Failures are isolated per project. Docs (docs/guide.md, run.py docstring) and CHANGELOG are in scope. Criteria cover per-project start, opt-out, no restart on reconnect, failure isolation, an already-running loop, the log reason, docs, and unchanged existing tests.

Diagrams: none (single component).
Open questions: none. Overlap: none with open tickets.
Note: the flag choice is stated in Scope (`--from-answer`) because drive-loop.sh only tolerates a running loop with it. The "already running" criterion rests on an unverified assumption, which is listed in the ticket.
