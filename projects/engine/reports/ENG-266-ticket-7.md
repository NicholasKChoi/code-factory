# ENG-266 ticket report 7 (re-spec 2)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-266-drive-loop-plugin-updated.md

Chose rule (a). When a `plugin-updated` end's `release` failed (missing `lock` or `plugin.py`), the loop stops the renewer, waits `CODE_FACTORY_LOCK_LEASE` seconds, then writes the request. The stale lease has lapsed by then, so the bot's restart does not meet `HELD drive`. I picked (a) over (b) because it is local to the one end and changes neither the bot nor `--from-answer` handling. An end whose `release` succeeds writes at once.

Changed:
- Scope item 1's last paragraph now states the wait.
- Criterion 5 is tagged (respec 2). It asserts the lock is free when the request first appears, so `manager=held` at the write fails. It also asserts the request is not written before the lease lapses, and that a successful release has no wait.
- `## Re-spec 2 - 2026-12-21` is appended. Re-spec 1 stays.

`ticket-lint.py --graph` printed no errors. I did not run the self-check, since the ticket is high risk and spec-gate runs it. No diagrams changed. The diagram's `release` node already says a failed release goes on, so it is still true. The ticket has no open questions. Branch work: the implementer adds the conditional wait and updates `test_drive_loop.py`'s criterion-5 test at the write (the `manager=held` expectation).

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-266-drive-loop-plugin-updated.md
risk: high
questions: 0
