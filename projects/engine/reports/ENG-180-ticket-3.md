# ENG-180 ticket report (3): Re-spec 1

Ticket: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-180-board-followup-same-thread.md`

## Summary

"Post a board follow-up question in the thread of the item it follows". Bug, component bot, Risk high, about 190 business-logic lines (up from 140), Depends on none. I re-specced it against the five gaps in `ENG-180-spec-gate-2.md`, reading the code at `origin/main` 7992c24 (`bot/sync.py` `Sync.reconcile`/`settle`/`start`, `bot/board.py` `set_answer`/`FIELD_ORDER`, `bot/fake.py`, `commands/manage.md`, `docs/guide.md`, `templates/QUESTIONS.md`, `migrations/`, the `stateVersion` tests). Here is how each gap was handled:

1. **Migration number.** The literal `013` is gone. The migration takes the next number above the highest in `migrations/` at the implementer's base, and `stateVersion` is set equal to it. The number is re-checked at every rebase. Per the manager, there is no Depends on ENG-181. The test that pinned `stateVersion: 12` and a single pending migration (`test_pass_driver_migration.py`) must now hold whatever later migrations exist. The existing check in `test_task_clones_migration.py` (stateVersion equals the highest migration) carries the version criterion.
2. **Add/delete order.** `manage.md` now says to add the follow-up before deleting the answered item, and why. Criterion 2 covers two orders: add, reconcile, delete; and add plus delete before a reconcile. A third case is accepted as the documented behavior: delete, reconcile, add gives a new thread.
3. **Thread ownership.** A thread has one owner, the item `Sync.threads` maps it to. When several live items carry the same thread, the owner is the one no other names in `followup`. Ownership is resolved from the board before any post, replacing `setdefault`. `settle` runs only for the owner. A follow-up reuses a thread only when the item it names currently owns that thread. Criteria 8 to 10 are new:
   - a repeated reconcile while Qa, answered outside Discord, is still on the board;
   - two follow-ups of one item;
   - owner resolution with a stale or lost state file, in either file order.
4. **Withdrawn branch and order of operations.** The order is now stated: post or reopen, write the board field, rebind and drop `settled`, then save. On the reuse path a withdrawn item does not close a thread that a live item still holds. The two crash windows are spelled out: a repost into the same thread is accepted, and the ownership rule repairs a crash after the board write. Criteria 10 and 11 cover them.
5. **[mechanical] close-rule statements.** The `manage.md` "which closes its thread" clause is now in Scope and in criterion 14. My pattern search over `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `README.md`, `templates/` and `bot/*.py` found no other site. The outside-answer archive statement in `docs/guide.md` stays true for the owner, and Scope says so.

Changed or new criteria carry the `(respec 1)` tag: 2, 8, 9, 10, 11, 13, 14. I added a `## Re-spec 1 - 2026-11-28` section. No branch work exists yet.

`ticket-lint.py --graph ... --spec /home/choin/git/code-factory origin/main <ticket>` printed no errors or warnings. The ticket is high risk, so the spec-gate item self-check is not mine to run; spec-gate runs it.

## Diagrams

One flowchart, because the change crosses components: manager, board, bot Sync, the bot state file, and the Discord thread. It now shows owner resolution and the state-file save.

## Open questions

none

## Overlap

ENG-181 also adds a migration and bumps `stateVersion`. Neither ticket hardcodes the number any more, and the pinned test is now a rule, so whichever ticket merges second renumbers at rebase. Nothing else overlaps.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-180-board-followup-same-thread.md
risk: high
questions: 0
