# ENG-207 ticket report

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-207-taken-leftover-pid-reuse.md`

Bug, component bot, risk high (adjacent to "No owner answer is lost"), ~40 LOC, Depends on ENG-191 (not integrated; read at branch tip `eng-191-take-request-crash-keeps-request`, where `pid_running`, `leftovers`, `take_request` live; at origin/main they do not exist). The fix: a `.taken` leftover is live only when the process that took it still holds the pid. The bot records a start identity (in the taken name or similar) and `leftovers` compares it with the current holder's. Unreadable identity and pid-only names keep ENG-191 handling. Mechanism is left to the implementer. Five criteria, each with a test that fails at the base. Diagram: state diagram. Open questions: none. Unverified assumption: a per-process start identity exists and is stable (`/proc` stat or `ps lstart`).

Lint: no errors. sibling-overlap warnings stand: `docs/guide.md` is a conditional one-sentence edit and `bot/tests/test_discord.py` is shared with ENG-180 (in_review, Sync tests, a different test class from `RequestLoopTest`), so they can run in parallel; the other open tickets name only the guide.

Docs line: `docs/guide.md` drive request paragraphs.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-207-taken-leftover-pid-reuse.md
risk: high
questions: 0
