# ENG-180: Post a board follow-up question in the thread of the item it follows

- **Type**: Bug
- **Component**: bot
- **Milestone**: none
- **Priority**: medium
- **Risk**: high
- **Invariants**: State upgrades are never skipped (the board format gains a field); No owner answer is lost (bot/** paths; replies in a reused thread must still reach the right item); Rules agree across agents (manage.md and the template state the same field rule); Merging stays gated and Plugin paths stay portable (manage.md is edited; the added line touches neither)
- **Unverified assumptions**: a message sent to an archived public Discord thread by the bot reopens it, or `edit(archived=False)` on it succeeds, so a follow-up can be posted into a thread the bot already archived; a thread the bot archived earlier is still fetchable by `fetch_channel` until it is deleted; a fetched `discord.Thread` reports `archived` (faked by `FakeThread.archived` in `bot/tests/test_discord.py`), and `fetch_channel` raises `discord.NotFound` for a thread deleted outside the bot, so the follow-up falls back to a new thread (faked by `FakeClient.fetch_channel`)
- **LOC estimate**: 190 (bot/sync.py thread ownership, reuse path, and withdrawn branch ~80, bot/discord_transport.py in-thread post ~20, bot/fake.py ~10, bot/board.py field validation ~10, migration ~45, template and prose lines)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item "A free-form Discord reply that leads to a follow-up question opens a new thread and closes the old one" (owner via session, 2026-11-28)

## Context

When the owner answers an item with a free-form reply and routing that answer files a follow-up question, the bot opens a new thread for the follow-up and closes the old thread, so the owner loses the conversation (seen as Q118 then Q123). The cause is in `bot/sync.py`: `Sync.reconcile` posts every item without a `thread` field through `transport.post`, which always creates a thread, and closes every thread no live item holds once the manager deletes the answered item; nothing on the board says that one item continues another.

Docs: `docs/guide.md` Answering questions from Discord

## Scope

Add an optional board field `followup: Q<n>` naming the item this one continues. The manager sets it; the bot reads it.

- `bot/sync.py`, thread ownership (the rule every other bullet uses): a thread has at most one owner, the item `Sync.threads` maps it to, and an item acts on a thread only while it owns it. When several live items carry the same `thread` (a followed item still on the board keeps its `thread` field after its follow-up takes the thread), the owner is the one no other of them names in `followup`; when the board leaves that undecided (none or several such items), the owner `Sync.threads` already holds stays, if it is one of them. `Sync.reconcile` resolves the owner of every thread on the board from this rule, replacing today's `Sync.threads.setdefault`, before it posts any unposted item, so the result does not depend on item order in the file or on the state file surviving (a lost or stale state file maps the thread to the follow-up, not to the followed item). Whenever a thread's owner changes, its `settled` entry is dropped. `Sync.settle` runs only for the item that owns its thread, so a followed item answered outside Discord neither re-archives the follow-up's thread nor posts its "answered outside Discord" message again on later reconciles.
- `bot/sync.py`, reuse path in `Sync.reconcile`: an unposted item with `followup` is posted into the thread whose current owner is the item it names (found through `Sync.threads` after ownership is resolved, so it works whether the named item is still on the board or the manager deleted it since the last reconcile). When no open thread is owned by the named item (never posted, its thread already closed or deleted per `Sync.closed`, the thread already taken by another follow-up of the same item, or the id is unknown), the follow-up gets a new thread as today. A chain (a follow-up of a follow-up) works the same way. Order of operations on the reuse path: post the question into the thread (reopening it if archived), write the follow-up's `thread` field through `board.update`, then rebind `Sync.threads[thread]` to the follow-up and drop the thread's `settled` entry, then save the state file at the end of the reconcile as today. Because the thread then belongs to a live item, deleting the followed item does not close it; it closes when its owner (the follow-up, or a later follow-up of it) is deleted.
- `bot/sync.py`, withdrawn branch (the `KeyError` from `board.update` when the item was deleted while posting): on the reuse path the thread is not closed while it has a live owner. The thread keeps its previous owner, as if the follow-up had never been added: the bot posts a withdrawn notice in it, and the end-of-reconcile sweep closes it only when no live item holds it; a thread the previous owner had settled is left archived. A new thread opened for a withdrawn item is closed as today.
- `bot/sync.py`, crash windows on the reuse path: a crash after the in-thread post and before the board write leaves the follow-up without a `thread` field, so a restart posts it into the same thread again (accepted: one repeated question message, where today's new-thread path leaves an orphan thread). A crash after the board write and before the state file is saved is repaired by the ownership rule on the next reconcile: the thread maps to the follow-up, the follow-up is not posted again, and `Sync.start`'s `missed` call (which runs after `reconcile`) routes replies sent meanwhile to the follow-up.
- `bot/sync.py` `Transport` protocol, `bot/discord_transport.py` `DiscordTransport`, `bot/fake.py` `FakeTransport` (the only transport fake with a `post`; `bot/tests/test_discord.py` fakes the Discord client, not the transport): a way to post an item's question into an existing thread, with the same owner mention and option buttons as a new thread's first message, and reopening the thread when it is archived. The thread keeps its original name.
- `bot/board.py`: `followup` is a known field kept in a stable position before `thread` (`FIELD_ORDER`), accepted by `add` and `set`, and rejected with the existing value error unless it is a single `Q<digits>` id. Update the module docstring only if it lists fields.
- `templates/QUESTIONS.md`: document `followup` in the item shape and say what it does in one line (the bot posts the item in that item's thread and keeps the thread open until this item closes); the preamble's statement that the bot fills `thread` stays true.
- `commands/manage.md`, where item filing is described (the Owner questions Filing step): when routing an owner answer files a follow-up question to the owner, add it with `followup=<id of the answered item>` before deleting the answered item. State it once there. The order matters: the bot reconciles on every board write, so a delete that lands and is reconciled before the add closes the answered item's thread and the follow-up then gets a new thread.
- Statements of the rule "deleting an answered item closes its thread" that become untrue and are edited to name the follow-up exception (found by searching `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `README.md`, `templates/`, and `bot/*.py`): `commands/manage.md` the "At the start of every mode" bullet (`$B delete <id>`, "which closes its thread"); `docs/guide.md` Answering questions from Discord, the paragraph saying the bot posts "Qn is closed" and archives the thread when the manager deletes the answered item; the `bot/sync.py` module docstring ("each thread whose item the manager deleted gets closed"). `docs/guide.md`'s statement that an item answered outside Discord has its thread archived stays true (it holds for the thread's owner) and is not edited.
- New migration in `migrations/` (`required: no`, `unattended: yes`, header contract per `commands/upgrade.md` Writing a migration), named `<n>-board-followup.sh` where `<n>` is the next number above the highest in `migrations/` at the implementer's base, and `templates/REPO.md` `stateVersion` set equal to `<n>`. Another ticket may take a number first: re-check the number at every rebase and renumber the file, `stateVersion`, and the test that names the migration path together. The migration: for each `projects/*/QUESTIONS.md` whose item-shape block lacks a `followup:` line, insert the template's line there; a board without the shape block, or with the line, is left byte-identical; idempotent; exits 0 and says what it did per project. Existing items and the `next:` line are never touched.
- Existing tests: a test of the changed behavior (a deleted answered item closes its thread; an unposted item opens a new thread; `setdefault` keeps the first mapping) gets the new expectation only where its items carry `followup`; every other test keeps its assertions. Tests that pin the template's `stateVersion` or the exact list of pending migrations are changed to hold whatever later migrations exist (the earlier migration is among those listed pending, the template's `stateVersion` is at least that migration's number), not to pin this ticket's number; the search of `tests/` and `bot/tests` for `stateVersion` and `state-version.sh` found one, `tests/acceptance/test_pass_driver_migration.py` `test_listing_headers_and_template` (example). `tests/acceptance/test_task_clones_migration.py` already checks that `stateVersion` equals the highest migration number and keeps its assertions.

**Out of scope:** reopening a thread the bot already deleted; applying `followup` to queued items differently from other queued items (a queued follow-up posts when promoted, in the thread if its named item still owns an open one, else a new one); a Discord UI change; changing how the manager routes answers beyond setting the field and ordering the add before the delete.

## Diagrams

Crosses the board file and the bot; the thread owner changes hands inside `Sync.reconcile`.

```mermaid
flowchart LR
  M[manager: board.py add followup=Qa, then delete Qa] -->|QUESTIONS.md write| B[(board)]
  B -->|reconcile reads items| S[bot Sync]
  S -->|resolve owner of each thread on the board| S
  S -->|post item into thread owned by Qa, reopen if archived| D[Discord thread]
  S -->|write thread field on follow-up| B
  S -->|rebind thread to follow-up, drop settled, save| ST[(bot state file)]
  D -->|owner reply| S
  S -->|set_answer on follow-up| B
```

## Acceptance criteria

- [ ] A regression test in `bot/tests/test_sync.py` fails at the base and passes after: an open answered item Qa has a thread, a follow-up item Qb is added with `followup=Qa`, and after `reconcile` Qb is posted into Qa's thread (no new thread created), Qb's `thread` field is that thread, and the thread maps to Qb.
- [ ] (respec 1) Deleting Qa keeps the thread open in both orders the manager can produce: Qb added and reconciled before Qa is deleted, and Qb added and Qa deleted before the bot reconciles again; a test per order fails if the old-thread close message is posted or a new thread is created. A third test covers Qa deleted and reconciled before Qb is added: Qb gets a new thread and nothing is posted into Qa's closed thread.
- [ ] An owner reply in the reused thread is recorded as Qb's answer and never as Qa's; a test fails if the thread still maps to Qa.
- [ ] When Qa's thread is already closed or deleted (it is in `Sync.closed`), or Qa never had one, Qb gets a new thread; a test fails if the bot posts into a closed or unknown thread.
- [ ] Deleting Qb closes the thread once; a follow-up of Qb works the same way (chain of three items on one thread).
- [ ] After a restart (a new `Sync` on the same state file) a follow-up already posted is not posted again, and a reply sent to the thread while the bot was down reaches Qb via `missed`.
- [ ] A thread Qa had settled (answered outside Discord) is reused by Qb, and Qb answered outside Discord later is announced in that thread (the old settled mark does not suppress it).
- [ ] (respec 1) While Qa, answered outside Discord, stays on the board after Qb took its thread, repeated reconciles post no further message in the thread and do not archive it; a test fails if Qa's outside answer is announced or its thread archived again after the rebind.
- [ ] (respec 1) Two follow-ups of one item (Qb and Qc, both `followup=Qa`): the first posted takes Qa's thread and the second gets a new thread; a reply in Qa's thread still answers the first, and a test fails if the second rebinds that thread.
- [ ] (respec 1) The thread's owner comes from the board, not the state file's history: with Qa and Qb both on the board carrying the same `thread` (in either file order) and a state file that maps the thread to Qa or holds no mapping (the crash after the board write and before the save), a new `Sync`'s `start` maps the thread to Qb, does not post Qb again, and routes a missed reply to Qb; a test fails if the first item seen with the thread keeps it.
- [ ] (respec 1) Qb deleted between the in-thread post and its `thread` field write (the withdrawn branch on the reuse path) leaves the thread mapped to Qa and open while Qa is on the board, and closes it once Qa is gone too; a test fails if the reuse path closes the thread while Qa still holds it.
- [ ] `board.py` accepts `followup=Q<digits>` on `add` and `set`, writes it before `thread` in the item, and rejects other values (empty is the existing delete-field behavior on `set`); a test covers the accepted form, a rejected form such as `followup=118`, and a round trip that leaves the field unchanged on re-render.
- [ ] (respec 1) A test on the migration (`tests/acceptance`, on `fixture.py` like the other migration tests) covers: a board with the item-shape block and no `followup:` line gets the line once; a second run changes nothing; a board that already has it, and a board without the shape block, are byte-identical afterwards; `state-version.sh` lists the new migration as pending for a state dir one version below it. `templates/REPO.md` `stateVersion` equals the highest migration number (the existing check in `tests/acceptance/test_task_clones_migration.py` passes), and no test pins the new number as the last migration.
- [ ] (respec 1) Prose, review-checked: `templates/QUESTIONS.md` item shape lists `followup`; `commands/manage.md` says once, in the filing step, to add a follow-up with `followup=<answered id>` before deleting the answered item; `commands/manage.md`'s "which closes its thread" clause, the `docs/guide.md` close paragraph, and the `bot/sync.py` docstring each name the follow-up exception, and none of them says every deleted answered item closes its thread.
- [ ] Pre-existing tests keep their assertions except where Scope says a test of the changed behavior or a pinned `stateVersion` or pending list gets the new expectation; the implementer lists every test it edits.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-28

- Underspecified: the migration number (collides with a sibling ticket), the manager's add/delete order, which item owns a thread several live items carry (settle, restart mapping, two follow-ups of one item), the withdrawn branch and crash windows on the reuse path, and one manage.md statement of the close rule.
- Changed: Scope states a thread-ownership rule resolved from the board before posting, the reuse path's order of operations and withdrawn and crash behavior, add-before-delete in manage.md, the manage.md close clause, and a migration numbered at implementation time; criteria 2, 8 to 11, 13 and 14 are new or rewritten.
- Branch work: none exists yet.

## Rework 1 - 2026-11-28 (review)

### Findings

- bot/tests/test_sync.py:366, :379, :431 repeat the same four-line settled setup.
- bot/tests/test_sync.py:269, :331, :338, :355 repeat the same three-line follow-up setup.

### Required fixes

- [x] bot/tests/test_sync.py:366 - Add `async def settled(self)` beside `answered`. It adds an item, reconciles, records `board.set_answer(b, qa, "net", "terminal")` through `board.update`, reconciles, and returns the id. Replace the repeated four-line setup at `:366-369`, `:379-382` and `:431-434` with `qa = await self.settled()`. Keep the answer "net" and change no assertion.
- [x] bot/tests/test_sync.py:269 - Add `async def reused(self)` beside `answered`. It runs `qa = await self.answered()`, `qb = self.add("Net of what?", followup=qa)` and `await self.sync.reconcile()`, and returns `(qa, qb)`. Replace the repeated setup at `:269-271`, `:331-333`, `:338-340` and `:355-357` with `qa, qb = await self.reused()`. Change no assertion.

## Rework 2 - 2026-11-28 (owner)

Owner answered Q176 with Fix A (tech-lead blocker: a late tap on an old option button in a handed-over thread records the follow-up's answer for that letter).

### Findings

- bot/sync.py:225-232 and bot/discord_transport.py:157-172: `Sync.handle` resolves a press by thread only and maps the letter through the follow-up's options, so a tap on the earlier item's old button answers the wrong item or is silently lost.

### Required fixes

- [x] bot/discord_transport.py (`buttons()`, `on_interaction`) - put the question id in the button `custom_id` as `cfq:<Qid>:<letter>`, still accepting the old `cfq:<letter>` form (no id), and carry the id on the `Answer` the press produces.
- [x] bot/sync.py (`Sync.handle`) - refuse a press whose question id is not the thread's current owner: record nothing and reply that the earlier item is closed and to tap an option on the current one (name both ids). A press with no id behaves as before.
- [x] bot/tests/test_discord.py and bot/tests/test_sync.py - add a test that presses the earlier item's button after the thread is rebound to the follow-up and asserts the follow-up's answer is unchanged and the refusal reply is sent; add a test that the legacy `cfq:<letter>` id still answers the thread's current item.

## Rework 3 - 2026-11-28 (review)

### Findings

- bot/tests/test_sync.py:283-461: about 40 items have no valid mutation record at the tip (commit e065efb rewrote `Sync.post` and `Sync.followed` after the implementer-5 record).
- bot/sync.py:4: module docstring contradicts Rework 2's refusal.

### Required fixes

- [x] bot/tests/test_sync.py:283 - In a `mutate-ENG-180` scratch at the tip, re-run against the current `Sync.post` and `Sync.followed` (rewritten in e065efb after the implementer-5 record) the implementer-5 breaks for the items below. Breaks to re-run:
  - `followed` returns None
  - `followed` defaults to the newest thread
  - `followed` requires the named item on the board
  - skip `post_into`
  - ignore the `post_into` result
  - skip the board write
  - skip the rebind
  - the rebind keeps `settled`
  - rebind before the board write
  - the reuse path posts "<old> is closed."
  - the new-thread path skips the mapping
  - withdrawn notice always through `reply` / always through `close`
  - drop the withdrawn notice

  Items: test_sync.py:283 test, :285, :286, :287, :288, :290 test and both :292 rows, :301, :302, :333 rows "never posted"/"thread gone"/"unknown id", :340, :341, :343 test, :346, :359 test, :367, :374 test, :380, :383 test, :388, :391, :399, :403 row "same reconcile", :411, :412, :438 test, both :440 rows, :455, :457, :458. Record one row per item, with its current failing `file:line`, in the new implementer report.
- [x] bot/sync.py:4 - (text) replace `each owner reply or button press becomes the item's answer through
  board.set_answer.` with `each owner reply or button press becomes the answer of the item that owns its thread, through board.set_answer, except a press on a button an earlier item left in the thread, which is refused.`
