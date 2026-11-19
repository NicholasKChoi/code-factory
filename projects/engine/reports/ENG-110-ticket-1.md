# ENG-110 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-110-control-request-path-try.md

Bug, scripts, low risk, ~5 LOC, Depends on none. Cause: `write_request` in `scripts/control.py` computes `intake.drive_request_path(project)` (which calls `intake.state_dir()` and its `os.makedirs`) before its `try`, so the OSError escapes as a traceback. `drive` is shielded by the earlier `lock.sh status` step, so only `file` with `driveOnAnswer: true` reaches it. The ticket has one regression test: `file` with an uncreatable state dir exits 1, names the step on stderr, prints no traceback, and still files the item.

No dependency on ENG-109: it changes `fit`, `waiting` and the callers, and this ticket only touches `write_request`. ENG-109 itself lists request path handling as out of scope.

Diagram: none required. Open questions: none. Lint: clean (exit 0).
Low-ticket spec checklist (items 1-15) was not walked item by item; only ticket-lint was run.
