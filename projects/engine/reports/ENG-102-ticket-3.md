# ENG-102 ticket re-spec (Re-spec 1)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-102-bot-drive-status-slash-commands.md

## Summary

"Question bot /drive and /status; slash commands run control.py; request consumer and heartbeat". Component bot, risk high, about 175 business-logic lines (up from 160 for the startup coroutine). Depends on ENG-100 and ENG-101. I folded in the blocking gap and the notes from spec-gate round 2 (reports/ENG-102-spec-gate-2.md).

- **Gap 1 (untested startup order)**: Scope "Startup wiring" now keeps only the "logged in as" log line and the `if router.syncs: return` reconnect guard in `on_ready`. Everything past the guard moves into one module-level startup coroutine. It runs `write_alive`, then the slash sync (a failure is logged and the rest still runs), then the per-board syncs, then `start_boot_drives`, then the discovery and `request_loop(boards, booted)` tasks. The Discord-bound steps are passed in as arguments, and the other steps are called through `run` names, so a test can stub them. Placement is settled: `write_alive` runs after the guard, once per process, and the running `request_loop` keeps the file fresh after a reconnect. A new `(respec 1)` criterion checks the recorded call order and that `request_loop` gets exactly the returned `booted` set. It also checks that a failing slash sync does not stop startup.
- **Note: `write_alive` failure wording**: the criterion now says that when `write_alive` raises, every served project's request in that sweep still starts and the next sweep still runs. Tagged `(respec 1)`.
- **Note: zombie after kill**: Scope `run_control` says a timed-out child is killed and then awaited. There is no criterion for it. Since Python 3.12, asyncio's child watcher reaps the child anyway, so no test could fail on it.
- **Note: shared state dir**: Unverified assumptions now say the systemd bot and a session must resolve the same `HOME`/`XDG_STATE_HOME`. It also notes that `run.STATE_DIR` is computed at import, handles an empty `XDG_STATE_HOME` differently, and is kept only for logs and thread state.
- **Note: `TASK-GRAPH.md` for the real-`control.py` case**: Tests scope now says the temp project needs a `TASK-GRAPH.md`.
- **Note: closed command list**: left as is. It is the design's own set.

The diagram's `on_ready` edge now shows the startup coroutine and its numbered steps.

## Checks

- `ticket-lint.py --graph ... --spec ... origin/main`: exit 0, no errors or warnings.
- I checked against origin/main `bot/run.py`: the `on_ready` reconnect guard, the slash sync's try/except, and the per-board `Sync` loop exist as the ticket describes them.
- The spec-gate self-check (items 1-15) does not apply because the risk is high; spec-gate runs on this ticket.

## Diagrams

The cross-component flowchart (updated) and the `request_loop` sweep read, act, record description (unchanged).

## Open questions

none

## Overlap

None new. ENG-103 owns the guide's session paragraph, the README Quick start block, and `commands/manage.md`, as before.
