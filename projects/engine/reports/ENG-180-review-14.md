# ENG-180 review 14 (full, origin/main...65c4994)

Scratch: `review-eng-180-board-followup-same-thread` at 65c4994ee3f83ddebd309f9b2aedc85e7a6f6427. Diff base: `origin/main` (merge base 7992c24). The branch has 6 commits: ff6a96d, 5ab67c0, 36fb966, e065efb, de5f13a and 65c4994 (Rework 3).

Tip note: the launch prompt named e065efb4276ead02b43a1b0643b67926fb05cde2 as the branch tip. The task checkout and the fetched branch are both at 65c4994, which is what implementer-13 reports. e065efb is an ancestor three commits back. This review covers 65c4994.

## Blocking findings

None.

## Rework 3 required fixes

1. Mutation records for the items listed in Rework 3: landed. Implementer-13 has one row per listed item, all run at 65c4994 against the current `Sync.post` and `Sync.followed`. I checked each row against `mutation-items.sh <scratch> origin/main`:
   - every listed item has a row;
   - every row fails on the item's own line, or on its own row's subTest.
   - For :341 and :412, the broad "skip the mapping" break failed in the `answered()` setup at :258. The implementer did not count that failure. It recorded a narrower working variant instead (no mapping for a follow-up on the new-thread path), which fails on each item's own line. That meets the rule.
   - The "followed returns None" row (base behavior) fails on :285, the regression assertion.
2. bot/sync.py:4 docstring: landed verbatim. bot/sync.py:5-7 reads "each owner reply or button press becomes the answer of the item that owns its thread, through board.set_answer, except a press on a button an earlier item left in the thread, which is refused." `Sync.handle` (bot/sync.py:227-243) makes this true. The facts the old sentence stated all survive: the board is the source of truth, each item without a thread gets posted, each thread no live item holds gets closed, and answers go through board.set_answer.

## Acceptance criteria

1. Regression test fails at base: pass. test_sync.py:283. Implementer-5 records the failure at base 7992c24, on the posts assertion (`['1001','1002'] != ['1001']`). Implementer-13 reproduces the base behavior at the tip with `followed` returning None, which fails at :285.
2. Deleting Qa keeps the thread open in both orders, and the third order: pass. The two orders are test_sync.py:290. The third (Qa deleted and reconciled first) is test_sync.py:304 row "closed" and test_board_followup_cli.py:93.
3. A reply in the reused thread answers Qb: pass. test_sync.py:343.
4. A closed, deleted, or never-posted Qa, or an unknown id, gives Qb a new thread: pass. test_sync.py:304 (four rows) and test_discord.py:269.
5. Deleting Qb closes the thread once, and a chain of three works: pass. test_sync.py:359.
6. A restart does not repost, and `missed` reaches Qb: pass. test_sync.py:374.
7. A settled thread is reused, and Qb's outside answer is announced: pass. test_sync.py:383.
8. A settled Qa stays quiet after the rebind: pass. test_sync.py:393. The owner guard is at sync.py:188.
9. Two follow-ups of one item: pass. test_sync.py:401.
10. The owner comes from the board, not the state file: pass. test_sync.py:414 (four rows) and `Sync.own` at sync.py:136-156.
11. Withdrawn on the reuse path: pass. test_sync.py:438 and sync.py:170-176.
12. board.py `followup` accept, reject, order, and round trip: pass. test_board.py:153 and test_board_followup_cli.py:58 and :67.
13. Migration test, `stateVersion`, and no pinned number: pass. test_board_followup_migration.py covers it, and the template has `stateVersion: 13`. Current origin/main (fetched now, 3 commits ahead) still ends at 012-pass-driver.sh, and `git merge-tree` merges cleanly. test_pass_driver_migration.py:117 and :124 do not pin the number.
14. Prose: pass.
   - templates/QUESTIONS.md:46-47 lists `followup`.
   - manage.md:590-594 states the add-before-delete rule once, in Filing.
   - manage.md:611-612 names the exception.
   - guide.md:435-438 names the exception.
   - The sync.py docstring names the exception.
   - None of them says every deleted answered item closes its thread.
15. Pre-existing tests keep their assertions: pass.
   - test_pass_driver_migration.py :117 and :124 change as Scope allows.
   - test_discord.py:160 changes because of the custom_id format the owner chose in Rework 2.
   - No other pre-existing assertion changed.
16. No INVARIANTS.md regressions: pass (see below).

## Invariants

- No owner answer is lost (bot/**): holds.
  - Text replies and legacy presses route to the thread's owner.
  - A refused press is the owner's chosen behavior. The refusal reply names the current item.
  - Late acknowledgment (discord_transport.py:167-170) still reaches `handle`.
  - A crash after the board write is repaired by `own` before `missed` runs (test_sync.py:414).
- State upgrades are never skipped: holds. Migration 013 adds the field, and templates/REPO.md has `stateVersion: 13`.
- Rules agree across agents: holds. A grep of agents/, commands/, pipelines/, references/ and docs/ for the close rule and `followup` finds only the edited statements, and they agree.
- Merging stays gated and Plugin paths stay portable: hold. No gh calls and no path references were added.

## Bot reconciliation

There is no `reviewBot` block in REPO.md, so this section does not apply.

## Lint and tests

- `commands.lint` through run.sh: exit 0 (bash -n, py_compile, shellcheck present).
- `commands.unit` with discord.py 2.4.0 on PYTHONPATH (installed into a scratch dir): 131 tests, OK, none skipped.
- `mutation-items.sh <scratch> origin/main`: checked against implementer-5, implementer-11, implementer-13 and acceptance-test-10. Acceptance-test-10 owns test_board_followup_cli.py.

## Non-blocking notes

- Record judgment, which matches review-12:
  - Rework 1 (5ab67c0) moved setup into the `reused()` and `settled()` helpers, byte for byte.
  - Rework 2 added `**fields` to `reused()`, which has no effect when empty.
  - Implementer-5 records these items against code the later commits did not change (sweep, `start`, `settle`, the reconcile owner guard): test_sync.py:372, :381, :385, :398, :461.
  - I count those records as still valid, because the test change is a pure extraction.
- Ownership edge case, consistent with the Scope rule: Qb takes Qa's thread, then Qb is deleted while Qa is still on the board. `own` hands the thread back to Qa (the only holder), so it stays open until Qa is deleted. If Qa was answered outside Discord, its outside answer is announced and the thread archived again, because the rebind dropped `settled`. The manager's add-then-delete order makes this rare.
- In discord_transport.py:78-79, a `Forbidden` from `edit(archived=False)` on a locked thread propagates out of `reconcile`, the same way a failing `post` already does. This was noted earlier.
- guide.md does not mention the refusal reply for an earlier item's button. The ticket does not ask for it.
- The branch is 3 commits behind origin/main. It merges cleanly, and 013 is still free.

## Coverage

- Files reviewed, all 15 changed:
  - bot/sync.py, bot/discord_transport.py, bot/fake.py, bot/board.py;
  - bot/tests/test_sync.py, test_board.py, test_discord.py;
  - tests/acceptance/test_board_followup_cli.py, test_board_followup_migration.py, test_pass_driver_migration.py;
  - migrations/013-board-followup.sh, templates/QUESTIONS.md, templates/REPO.md;
  - commands/manage.md, docs/guide.md.
- Siblings compared: the new sync helpers against `answered` (test_sync.py:253), and the migration against migrations/012-pass-driver.sh.
- REPO.md checklists applied:
  - Every diff: migration and stateVersion, readers of the board format, rule consistency.
  - Bot: the press path still defers before `handle`; no new background task; board edits go through `board.update`.
  - Scripts: the migration's usage header and exit codes, and a tmp-file replace with no destructive step.
- UI inspection did not run: `commands.preview` is empty and there is no browser UI.
- Not reviewed: no Discord run against a live server. The ticket's unverified assumptions about archived-thread reopen and `fetch_channel` stay as the ticket lists them.

## Verdict
verdict: APPROVE
tip: 65c4994ee3f83ddebd309f9b2aedc85e7a6f6427
