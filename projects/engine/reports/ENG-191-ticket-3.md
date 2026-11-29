# ENG-191 ticket report 3 (re-spec 1)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-191-take-request-crash-keeps-request.md

Folded in all four spec-gate-2 gaps:
- Scope and criteria: unsignalable pid counts as live; malformed pid filename skipped and logged; atomic claim by rename to the recoverer's own pid; a crash during recovery is recovered later.
- New criteria for the end state in each precedence direction (no taken file or request remains, drive count 1, over two sweeps) and for a waiting leftover surviving.
- The guide.md decision [mechanical]: the drive request paragraph gains one sentence.
- Subprocess criterion requires `discord` importable and drops the without-`discord` clause.

Appended `## Re-spec 1`. ticket-lint printed no errors. No diagram change, no open questions, no overlap.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-191-take-request-crash-keeps-request.md
risk: high
questions: 0
