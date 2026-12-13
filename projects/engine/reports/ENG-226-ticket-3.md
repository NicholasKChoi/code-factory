# ENG-226 ticket author (re-spec 1)

Ticket: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-226-bot-drive-end-post.md`

## Summary

"The bot posts a drive's end to the owner on Discord" covers the bot component (`bot/run.py`, `bot/discord_transport.py`, `bot/fake.py`, plus the `docs/guide.md` rows). The estimate is about 250 business-logic lines, up from 230 because of the record holder and the `interrupted` field. Risk stays `high`. It depends on ENG-225 and ENG-223.

There are now 18 criteria, 4 of them new:
- the slow `ended` write after an `interrupted` post;
- a record write that keeps failing;
- the reason longer than the cap;
- the unlistable `reports/` directory, folded into the existing deleted-log criterion.

Six existing criteria are retagged `(respec 1)`: interrupted needs an old start time; the pause time comes from the last `paused until` line; an unrecorded log whose `summarize` fails stays unrecorded; notice handoff items use `kind: handoff`, and `new` ids missing from the board are skipped; the `start_up` mapping. The read/act/record diagram is updated to the new record fields and the write-failure path.

## How each spec gap was folded in

1. **Hotspots without criteria** (mechanical). Three cases are added:
   - (a) A record write that keeps failing posts once and logs the failure once per change.
   - (b) The slow `ended` write is rewritten to follow the design, see gap 5.
   - (c) An unlistable `reports/` keeps its entries while another project's deleted-log entry is dropped.
2. **Header cap.** The cap now holds always. When the first two lines alone are too long, the reason is shortened with `…` first, then the title if still needed. The owner mention is never cut. A new criterion uses a reason longer than `TEXT_MAX` and checks the length, the mention, and the title.
3. **Wiring.**
   - `start_board` in `main()` returns its `DiscordTransport`.
   - `start_up` keys the mapping on the `served_projects(boards)` entry: the unresolved dir, taking the transport from that dir's first board.
   - `start_up` passes the mapping, the start time, and a notice record holder.
   - The `start_up` test's `start_board` stub returns a distinct transport per board. `StartupTest` is named as an example.
4. **Sweep contract.**
   - The signature is now `drive_end_sweep(project, board, transport, started, record)`.
   - `summarize(log, board)` gets the served board, so `new` and the thread ids come from the board the transport's threads belong to.
   - A `new` id missing from the board is skipped.
   - "Older open handoff" now means open items with `kind: handoff` that are not in `new`.
5. **The `ended` repost: I followed the design** (`design/M5.md` Behavior rules, the sweep row "`interrupted` then the loop writes `ended`"). It is not clearly wrong. It is an accepted, explicit choice.
   - **The design's record cannot carry it.** The design's record (`{"ended", "pauses"}`) cannot represent that row. Recording an `interrupted` log as `ended: false` would repost it every sweep. Recording it as `ended: true` would drop the later `ended`, which is what the old ticket did.
   - **So the ticket adds a field.** The record gains `interrupted: bool`.
   - **What posts.** An end posts when it turns `ended` or turns `interrupted` against the record (and `notify` is true), or when `pauses` grows. A log recorded `ended: true` is never summarized again.
   - **Follow-up for the designer.** Only the bot reads the file, so no other ticket depends on the new field. Still, the record shape in `design/M5.md` "Notice record and message" no longer matches the ticket. The design's record line should gain `interrupted` the next time the design is edited.

Spec-gate's notes are folded in too:
- the pause time comes from the log's last `paused until` line, read by the sweep;
- an unrecorded log whose `summarize` fails is retried;
- the interrupted test passes an earlier start time through the new `request_loop` parameter;
- the `README.md` no-op is dropped from the docs line.

## Searches (items 2, 11, 17)

- **Tests that depend on the changed call:**
  - `bot/tests/test_discord.py` `StartupTest`: its `request_loop` stub takes `(boards, booted)` and its `start_board` stub returns `None`. Scope gives the rule.
  - `RequestLoopTest` and `tests/acceptance/test_take_request.py` `DRIVER` call `request_loop` without the new parameters and keep their assertions.
- **Docs and comments the change makes untrue:**
  - the `bot/run.py` module, `request_loop`, and `start_up` docstrings;
  - the `bot/discord_transport.py` module docstring;
  - the `docs/guide.md` `run.py` and `discord_transport.py` table rows and the "Answering questions from Discord" section;
  - the `bot/fake.py` header.
- **No other sites:** `README.md`, `scripts/question-bot.sh`, and `commands/` name no bot action list.
- **Rule exceptions:** none added.

## Lint

`ticket-lint.py --graph ... --spec /home/choin/git/code-factory origin/main` printed no errors. The warnings stand:
- **sibling-overlap on `docs/guide.md`** (ENG-224, ENG-227, ENG-228, ENG-231): it is a `hubFiles` entry, so no dependency is added.
- **sibling-overlap on `bot/board.py`, `lock.sh`, `scripts/drive-end.py`** (ENG-227): ENG-226 only calls or imports these. ENG-227 adds `footer` to `drive-end.py` and only reads the board. Both follow ENG-225 and can run in parallel.
- **review-only** on the `docs/guide.md` criterion: that criterion is doc text no test can run.

## Diagrams

The read/act/record flowchart is kept and updated: the record now has three fields, and the write-failure path is shown.

## Open questions

none

## Overlap

There is no work that another ticket deletes. ENG-223 changes `render()` in `bot/discord_transport.py`, and this ticket only adds methods, so ENG-223 stays a dependency.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-226-bot-drive-end-post.md
risk: high
questions: 0
