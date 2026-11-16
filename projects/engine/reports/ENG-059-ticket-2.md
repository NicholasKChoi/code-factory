# ENG-059 ticket (re-spec 1)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-059-bot-start-drive-at-boot.md

Folded in all five spec-gate 1 findings:
- Scope now requires a module-level async helper taking `boards` (dedupe by project dir, skip opted-out, per-project try/except with log, `start_drive(project, <boot reason>, "--from-answer")`), called once from `on_ready` after the `if router.syncs: return` guard. The reconnect criterion is a review check, since no test drives `on_ready`.
- Failing-project test: patch `run.start_drive` to raise for the first project; the second still starts and the helper returns normally.
- The running-loop criterion became "the stub receives `--from-answer <project>`"; the running-loop behavior stays in Unverified assumptions.
- The boot reason must contain `boot` and differ from the answer, filing, and discovery-due reasons, read from the stub's log.
- Docs scope names the guide.md discovery paragraph, the driveOnAnswer paragraph, and the CRON node, plus a boot-start sentence in the run.py docstring; the debounce is mentioned in the guide text. The accepted one-pass-per-project-per-restart cost is in Context.

Added a dedupe-per-project criterion. Appended Re-spec 1. Lint passes. No diagram, no open questions, no overlap with other tickets. LOC estimate 30.
