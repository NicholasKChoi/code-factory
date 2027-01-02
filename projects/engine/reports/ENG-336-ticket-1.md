# ENG-336 ticket report

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-336-auto-accept-going-with-override.md`

ENG-336 is a Feature in the `bot` component (M8, risk high, about 210 lines of business logic). It covers M8.3: auto-accept for opted-in board item classes.

- `board.auto_accept(factory)` reads the `autoAccept` block from REPO.md.
- `Sync.post` stamps an `auto` deadline on opted-in items that have a usable recommendation.
- `Sync.autoaccept()` fires overdue items through `record_answer` with source `auto`. `watch` calls it on every tick, and `start` calls it after the missed owner replies.
- `Sync.handle` takes an Override press, which sets `auto: off`.
- `discord_transport.buttons` adds the Override button and `render` adds the "Going with" line, both only when `auto` is a deadline.
- `fake.py tap <Q> override` sends the same Override press as the real button.
- `docs/guide.md` gets a bullet on auto-accept.

It depends on ENG-331, ENG-332, ENG-333 and ENG-335. ENG-333 is a dependency I added to the launch list (see the lint warnings below).

Tests are in `bot/tests/test_sync.py`, `test_board.py` and `test_discord.py`. The `test_discord.py` cases skip locally because discord.py is not installed, and run in CI.

Diagrams: a state diagram of the `auto` field and a flowchart of the fire and Override paths.

## Scope decisions beyond the outline

- **Overwrite guard.** `record_answer` gains `unanswered=True`, which returns `unchanged` when the item is already answered under the board lock. Without it, `autoaccept` could overwrite an owner answer that a terminal or `board.py answer` write lands between its read and its write. Those writers take only the board file lock, not `Sync.lock`. This edits a function ENG-331 adds, and ENG-331 is a dependency.
- **`Sync.settle` change.** `Sync.settle` must treat source `auto` like `discord`. Otherwise an auto answer would archive the thread with "answered outside Discord".
- **Startup order.** `start()` runs `autoaccept()` after the missed replies, so an owner reply sent while the bot was down wins.
- **Warning dedupe.** `auto_accept` warnings are emitted once per process, because `Sync` calls the reader every 2 s.
- **`autoAccept` legacy form.** The outline says the legacy form is tolerated, but `autoAccept` has no legacy form. I read it as: a missing block or a scalar value means nothing is opted in, with no exception.

## Lint and overlaps

- `ticket-lint.py --graph --spec` exits 0 with no warnings.
- **ENG-333 overlap.** Lint warned of sibling overlap with ENG-333 on `bot/tests/test_discord.py` and `docs/guide.md`. I set Depends on ENG-333 to clear it. The edits land in different sections, so the dependency only serializes the merge order.
- **ENG-334 overlap.** Lint warned on `README.md` because my Scope text mentioned it in a docs search list. I reworded it, and the ticket edits no README.

## Out-of-scope findings

- `bot/discord_transport.py:buttons` caps options at 25, so an item with 25 options plus the Override button would exceed Discord's 25 components per view. No board item has that many, so I left it.

## Verdict

verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-336-auto-accept-going-with-override.md
risk: high
questions: 0
