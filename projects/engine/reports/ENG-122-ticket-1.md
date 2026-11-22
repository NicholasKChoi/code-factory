# ENG-122 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-122-drive-pass-foreground-agents.md

Bug, component commands, standalone, Priority high, Risk standard, ~70 LOC, no dependencies, On merge none, Source GitHub issue #179.

Cause: `commands/manage.md` rule "foreground when no other agent is running" sends every concurrent launch to the background, and the "never end the turn" sentence is unverifiable. `scripts/drive-loop.sh` never inspects the stream for unfinished agents, and `tests/acceptance/test_drive_loop.py` stubs a pass with no agents.

Scope: (1) rewrite the manage.md drive-pass paragraph (no background agents; parallel agents in one message; ready gates wait for the next group) and reconcile other statements; (2) a stream check in drive-loop.sh that logs an `issue:` line and forces `changed=yes` when a background agent launch has no completion notification before the `result` event; (3) a drive-loop test case; (4) docs/guide.md and CHANGELOG.

Deviation from the issue's suggestion: it reads subagent `*.meta.json` under `~/.claude/projects`; I left that out of scope because that layout is not a contract, and used the stream instead.

Diagram: one flowchart (drive-loop.sh and the pass). Lint: ticket-lint with --graph and --spec printed nothing (clean).

Unverified assumption listed: the stream-json shape of a background launch and its task-notification. I saw the `run_in_background` tool_use and `task-notification` text in local session transcripts, not in a real `claude -p` stream. The implementer must confirm it against a stored pass stream.

Open questions: none. Overlap with other tickets: none found (ENG-117 touches lock.sh wait only).
Docs: `docs/guide.md` covers drive-loop but not agent launching; no proposed docs item.
