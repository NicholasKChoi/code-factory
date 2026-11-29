# ENG-180 review 12 (full, origin/main...de5f13a)

Scratch: `review-eng-180-board-followup-same-thread` at de5f13ac6812528f779b6c623607f4d6e2b76cd4. Diff base: `origin/main` (merge base 7992c24). There are 5 commits: ff6a96d, 5ab67c0, 36fb966 (acceptance-test's), e065efb (refactor of `Sync.post`/`Sync.followed`, which has no implementer report and no review-gate pass), and de5f13a (Rework 2).

## Blocking findings

1. bot/tests/test_sync.py:283-461 (items listed below) - test - Several items have no valid mutation record. Their only recorded breaks (ENG-180-implementer-5.md) were run at ff6a96d against `Sync.post` and `Sync.followed`. e065efb later rewrote both functions: one shared board write, a `reused` flag, and a new `followed` expression. No implementer report re-ran those breaks against the new code. Rework 1 also changed the setup of several of these tests (`reused()`, `settled()`), and Rework 2 changed `reused()`. Per the record rule, a break whose code changed after it was recorded does not match. I read e065efb and found it equivalent to the code it replaced. I did not run mutations, so that reading does not stand in for a record. Why it matters: this is the reuse path of a criticalPaths file, and none of the earlier gates checked these breaks against the current code. Items, with current line numbers from `mutation-items.sh`:
   - test_sync.py:283 test, :285, :286, :287, :288
   - :290 test and both :292 rows, :301, :302
   - :333 rows "never posted", "thread gone" and "unknown id", :340, :341
   - :343 test, :346
   - :359 test, :367
   - :374 test, :380
   - :383 test, :388, :391
   - :399
   - :403 row "same reconcile", :411, :412
   - :438 test, both :440 rows, :455, :457, :458

   Direction: in a `mutate-ENG-180` scratch at the tip, re-run the implementer-5 breaks for these items against the current `Sync.post`/`Sync.followed`. Breaks to re-run:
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

   Record one row per item, with current `file:line`, in the new implementer report.

2. bot/sync.py:4 - contract (text) - The module docstring sentence this diff edited says "each owner reply or button press becomes the item's answer through board.set_answer". After Rework 2, `Sync.handle` (bot/sync.py:230-233) refuses a press on a button an earlier item left in the thread and records nothing, so the sentence now says more than the code does. Facts to keep:
   - the board is the source of truth;
   - each item without a thread gets posted;
   - each thread no live item holds gets closed;
   - an owner reply or button press becomes an answer through board.set_answer.

   Direction: replace `each owner reply or button press becomes the item's answer through
board.set_answer.` with `each owner reply or button press becomes the answer of the item that owns its thread, through board.set_answer, except a press on a button an earlier item left in the thread, which is refused.`

## Acceptance criteria

1. Regression test, fails at base: pass. `test_followup_is_posted_into_the_followed_items_thread` (test_sync.py:283). The base failure is recorded in implementer-5 at the posts assertion (`['1001','1002'] != ['1001']`).
2. Deleting Qa keeps the thread open in both orders, plus the third order: pass. test_sync.py:290 covers the two orders as subTests. :304 "closed" and test_board_followup_cli.py:93 cover the third.
3. A reply in the reused thread answers Qb: pass. test_sync.py:343.
4. A closed, deleted, or never-posted Qa, or an unknown id, gives a new thread: pass. test_sync.py:304 table (4 rows) and test_discord.py:269.
5. Deleting Qb closes once, and a chain of three works: pass. test_sync.py:359.
6. After a restart there is no repost and `missed` reaches Qb: pass. test_sync.py:374.
7. A settled thread is reused and Qb's outside answer is announced: pass. test_sync.py:383.
8. A settled Qa stays quiet after the rebind: pass. test_sync.py:393.
9. Two follow-ups of one item: pass. test_sync.py:401.
10. The owner comes from the board, not the state file: pass. test_sync.py:414 (4 rows) and `Sync.own` at sync.py:135-155.
11. Qb withdrawn on the reuse path: pass. test_sync.py:438. sync.py:169-175 keeps the mapping, and the sweep closes the thread once Qa goes.
12. board.py `followup` validation, order, and round trip: pass. test_board.py:153 and test_board_followup_cli.py:58/:67.
13. Migration test, `stateVersion`, and no pinned number: pass. test_board_followup_migration.py. The template has `stateVersion: 13`, and origin/main's highest migration is still 012. test_pass_driver_migration.py:117/:124 no longer pin the new number.
14. Prose: pass, reading the template line, manage.md:590-594 and :611-612, guide.md:435-438, and the sync.py docstring for the follow-up exception. Finding 2 is a separate defect that Rework 2 introduced in the same docstring.
15. Pre-existing tests keep their assertions: pass. test_pass_driver_migration.py's two assertions are changed as Scope allows. test_discord.py:160's custom_id assertion changed because of Rework 2 fix 1, which changes the format it pins. test_button_press_records_the_option_text and test_expired_button_press_is_still_recorded are unchanged and now exercise the legacy id.
16. No INVARIANTS.md regressions: pass (see below).

Rework 2 required fixes:
- custom_id `cfq:<Qid>:<letter>`, with the legacy form still accepted: pass. discord_transport.py:51 and :171. `rpartition` gives `("", "", "A")` for the legacy `A` and `("Q12", ":", "A")` for `Q12:A`.
- The refusal names both ids and records nothing: pass. sync.py:230-233. It writes nothing to the board and calls no `on_answer`, which test_sync.py:352 asserts through `notified`.
- Tests: pass. test_discord.py:248 and :261, test_sync.py:348 and :354. Each one checks the state before the action and the change after it. Implementer-11 records a failing break, including the base behavior and the rejected alternative, for every Rework 2 item.

## Invariants

- No owner answer is lost: holds. Text replies and legacy presses behave as before. A refused press is the owner's chosen behavior (Fix A), and the owner is told which item is current, so nothing is dropped silently. Late acknowledgment (discord_transport.py:167-170) is unchanged and still reaches `handle`.
- State upgrades are never skipped: holds. Migration 013 adds the field, and the template's `stateVersion` is 13. Rework 2 changes no state format: the button id lives only on Discord.
- Rules agree across agents: holds. The grep of agents/, commands/, pipelines/, references/ and docs/ for the close rule and `followup` finds only the edited statements, and they agree.
- Merging stays gated and Plugin paths stay portable: hold. No gh or path changes.

## Bot reconciliation

There is no `reviewBot` block in REPO.md, so this section does not apply.

## Lint and tests

- `commands.lint` through run.sh: passed (bash -n, py_compile, and shellcheck, which is present).
- `bot/tests` with discord.py 2.4.0 on PYTHONPATH: 131 tests, OK, 0 skipped.
- `mutation-items.sh <scratch> origin/main` was checked against implementer-5, implementer-11 and acceptance-test-10. Acceptance-test-10 owns test_board_followup_cli.py. Implementer-11 covers the Rework 2 items. The gaps are finding 1.

## Non-blocking notes

- origin/main has moved past the merge base, so the branch needs a rebase. Migration 013 is still free there.
- docs/guide.md does not mention the refusal reply for an earlier item's button. The ticket does not require it, but the owner may want one line under Answering questions from Discord.
- In discord_transport.py:78-79, a `Forbidden` from `t.edit(archived=False)` on a locked thread propagates out of `reconcile`, the same way a failing `post` already does (tech-lead noted this too).
- A Rework 2 edge case: if the bot crashes between the in-thread post and the board write, the thread is still mapped to Qa, so a press on Qb's fresh button gets the reply "Qb is closed; tap an option on Qa". The restart reposts Qb, so nothing is recorded wrong.
- The terminal `tap` in bot/fake.py builds no question id. This is out of scope (implementer-11 notes it too).

## Coverage

- Reviewed all 15 changed files: bot/sync.py, bot/discord_transport.py, bot/fake.py, bot/board.py, the tests in bot/tests and tests/acceptance, migrations/013-board-followup.sh, templates/QUESTIONS.md, templates/REPO.md, commands/manage.md and docs/guide.md.
- Siblings compared:
  - the `press` helper against the inline interactions at test_discord.py:188-209;
  - the new sync helpers against `answered` at test_sync.py:253;
  - the migration against migrations/012-pass-driver.sh.
- UI inspection did not run: `commands.preview` is empty and there is no browser UI.
- The REPO.md Bot checklist was applied:
  - the press path still acknowledges within the window (`defer` comes before `handle`);
  - no new background task;
  - board edits go through `board.update`.
- The Scripts checklist was applied to the migration: usage header, exit codes, and tmp-file replace. It has no destructive step.

## Required fixes

- [ ] bot/tests/test_sync.py:283 - In a `mutate-ENG-180` scratch at the tip, re-run against the current `Sync.post` and `Sync.followed` (rewritten in e065efb after the implementer-5 record) the implementer-5 breaks for the items below. Breaks to re-run:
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
- [ ] bot/sync.py:4 - (text) replace `each owner reply or button press becomes the item's answer through
  board.set_answer.` with `each owner reply or button press becomes the answer of the item that owns its thread, through board.set_answer, except a press on a button an earlier item left in the thread, which is refused.`

## Verdict
verdict: REQUEST_CHANGES
tip: de5f13ac6812528f779b6c623607f4d6e2b76cd4
text-only: no
