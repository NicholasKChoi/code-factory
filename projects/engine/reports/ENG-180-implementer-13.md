# ENG-180 implementer report 13 (Rework 3)

- Ticket: ENG-180 (Bug, high risk). Corrective pass on Rework 3, which has two items. Both are done and ticked in the ticket.
- Branch: `eng-180-board-followup-same-thread`, base `origin/main`.
- Tip: 65c4994ee3f83ddebd309f9b2aedc85e7a6f6427. That is one new commit on de5f13a.
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-180-board-followup-same-thread
- `checkout.sh task` printed "reused ... de5f13a". The branch was not rebased.
- Own-commit check: skipped. Before the call the checkout held no `origin/eng-180-board-followup-same-thread` ref.

## Files touched

- `bot/sync.py`: the module docstring sentence, replaced with the exact text Rework 3 gave.
- Ticket file: ticked the two Rework 3 boxes.

## Tests run

- `commands.unit` through run.sh: 131 run, OK, 40 skipped. The skips are the classes that need discord.py, which is not installed here (REPO.md Tooling gaps).
- `test_sync` alone in the scratch at the tip, before any break: 36 run, OK.
- Invariants these tests encode (unchanged from implementer-5):
  - A follow-up is asked in the thread of the item it names, with no new thread.
  - That thread is rebound to the follow-up after the board write.
  - The thread's `settled` mark is dropped on the rebind.
  - On the withdrawn branch, the thread stays with its previous owner.
  - Without an open thread owned by the named item, the follow-up gets a new thread.
- No acceptance spec was added or edited in this pass.

## Pre-existing tests edited

None.

## Doc claims

- `bot/sync.py` module docstring: "each owner reply or button press becomes the answer of the item that owns its thread, through board.set_answer, except a press on a button an earlier item left in the thread, which is refused."
  - This is the text review supplied, applied verbatim.
  - It is true per `Sync.handle` (bot/sync.py:223-251):
    - `qid = self.threads.get(answer.thread)` picks the owner.
    - `if answer.question and answer.question != qid` replies with the refusal and records nothing.
    - Otherwise `board.set_answer(b, qid, ...)` records the answer.

## Pinned outputs

None.

## Bug regression at base

This pass did not change it. The record is in implementer-5:
- Test: `test_followup_is_posted_into_the_followed_items_thread`.
- Base: 7992c24.
- It failed on the posts assertion with `['1001', '1002'] != ['1001']`.

Below, the break "followed returns None" (the base's new-thread behavior) fails the same assertion at the current tip, now at test_sync.py:285.

## Mutation checks

Setup:
- The checks ran in scratch `mutate-ENG-180`, made with `checkout.sh scratch ... mutate-ENG-180 eng-180-board-followup-same-thread eng-180-board-followup-same-thread` at 65c4994.
- The task checkout was clean, so nothing was copied in.
- Provisioning: none was needed. `test_sync` uses only the stdlib, and `codegen` and `acceptanceSetup` are empty.
- Driver: /tmp/claude/implementer-ENG-180/mutate13.py. For each break it does an exact one-occurrence string replace in the scratch's `bot/sync.py`. It then runs that one test with `PYTHONDONTWRITEBYTECODE=1`, prints the last test_sync.py line in each failing traceback, then runs `git checkout -- bot/sync.py` and `git diff --exit-code`.
- The scratch was clean (`git status --porcelain` empty) and was removed afterwards.

`tree-record.sh` on the task checkout:
- Before: empty status listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`.
- After: empty status listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`.
- The two match.

Line references:
- Item lines come from `mutation-items.sh <task checkout> origin/main`, run after the last code edit.
- Breaks are in `bot/sync.py` (S), at the current lines: `followed` at S:161, `reused` at S:165, board write at S:169, withdrawn notice at S:174-175, rebind at S:177-179.
- The new docstring line shifted these lines by one from de5f13a. The functions themselves are unchanged since e065efb.

| item | break | failed at |
|---|---|---|
| test_sync.py:283 test | S:161 `followed` returns None (base behavior: new thread) | test_sync.py:285 |
| :285 | S:161 `followed` returns None | test_sync.py:285 |
| :286 | S:165 skip `post_into` (`reused = bool(thread)`) | test_sync.py:286 |
| :287 | S:169 skip the board write on the reuse path | test_sync.py:287 |
| :288 | S:177 skip the rebind on the reuse path | test_sync.py:288 |
| :290 test | S:161 `followed` returns None | test_sync.py:301 (both rows) |
| :292 row "reconciled before the delete" | S:161 `followed` returns None | test_sync.py:301 [reconciled before the delete] |
| :292 row "deleted before the reconcile" | S:161 `followed` requires the named item on the board (rejected alternative) | test_sync.py:301 [deleted before the reconcile] |
| :301 | S:161 `followed` returns None | test_sync.py:301 |
| :302 | S:177 the reuse path closes the thread with "<old> is closed." before the rebind | test_sync.py:302 (both rows) |
| :333 row "never posted" | S:161 `followed` defaults to the newest thread | test_sync.py:339 [never posted] |
| :333 row "thread gone" | S:165 ignore the `post_into` result (`or True`) | test_sync.py:340 [thread gone] |
| :333 row "unknown id" | S:161 `followed` defaults to the newest thread | test_sync.py:339 [unknown id] |
| :340 | S:165 ignore the `post_into` result | test_sync.py:340 [thread gone] |
| :341 | S:177 the new-thread path skips the mapping for a follow-up | test_sync.py:341 (all four rows) |
| :343 test | S:177 skip the rebind | test_sync.py:346 |
| :346 | S:177 skip the rebind | test_sync.py:346 |
| :359 test | S:161 `followed` returns None | test_sync.py:367 |
| :367 | S:161 `followed` returns None | test_sync.py:367 |
| :374 test ("neither reposts") | S:169 skip the board write | test_sync.py:380 |
| :380 | S:169 skip the board write | test_sync.py:380 |
| :383 test | S:179 the rebind keeps `settled` | test_sync.py:391 |
| :388 | S:161 `followed` returns None | test_sync.py:388 |
| :391 | S:179 the rebind keeps `settled` | test_sync.py:391 |
| :399 | S:179 the rebind keeps `settled` | test_sync.py:399 |
| :403 row "same reconcile" | S:177 skip the rebind | test_sync.py:411 [same reconcile] |
| :411 | S:161 `followed` returns None | test_sync.py:411 (both rows) |
| :412 | S:177 the new-thread path skips the mapping for a follow-up | test_sync.py:412 (both rows) |
| :438 test | S:174 withdrawn notice always through `close` | test_sync.py:457 (settled=False) |
| :440 row settled=False | S:174 withdrawn notice always through `close` | test_sync.py:457 (settled=False) |
| :440 row settled=True | S:174 withdrawn notice always through `reply` | test_sync.py:457 (settled=True) |
| :455 | S:169 rebind before the board write (`threads[thread] = item.id` before `try`) | test_sync.py:455 (both rows) |
| :457 | S:174 notice always through `reply` / always through `close` | test_sync.py:457 (settled=True / settled=False) |
| :458 | S:175 drop the withdrawn notice | test_sync.py:458 (settled=False) |

Notes on the breaks:
- Every break on the Rework 3 list was re-run against the current `Sync.post` and `Sync.followed`.
- The broad "the new-thread path skips the mapping" break, which drops every new-thread mapping, fails inside the `answered()` helper at test_sync.py:258 for :412 and for three of the :333 rows. That is a setup failure, so those results were not counted. For :341 and :412 the table uses the narrower working variant: no mapping for a follow-up that got a new thread. It fails on each item's own line. The broad break still fails :341 on its own line in the "never posted" row.

## Codegen, build, lint

- codegen and build: not set in REPO.md.
- lint (`commands.lint` through run.sh, shellcheck present): clean.
- Not reproduced locally: the `DiscordTest` and other tests that need discord.py were skipped, because discord.py is not installed. CI installs it. This pass changed no code those tests cover.

## Invariant check

- No owner answer is lost: upheld. Only the docstring changed, and it now matches `Sync.handle`.
- State upgrades are never skipped: upheld. No change to any format.
- Rules agree across agents: upheld. Only the docstring wording changed.
- Merging stays gated and Plugin paths stay portable: upheld. Neither was touched.

## Unverified assumptions added

None.

## Out-of-scope findings

- The branch is behind origin/main (review-12 note). It was not rebased in this pass. Migration 013 was still free on origin/main as of review-12.

## Verdict
verdict: needs_review
tip: 65c4994ee3f83ddebd309f9b2aedc85e7a6f6427
