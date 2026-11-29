# ENG-180 implementer 11 (Rework 2)

- Ticket: ENG-180, corrective pass on `## Rework 2` (owner, Fix A). All three Required-fixes boxes ticked.
- Branch: `eng-180-board-followup-same-thread`; tip `de5f13ac6812528f779b6c623607f4d6e2b76cd4`.
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-180-board-followup-same-thread` (`checkout.sh task` reused it at e065efb, so the tip was unchanged. No `origin/eng-180-...` ref exists, so the own-commit check was skipped per common.md).

## Files touched (this pass, commit de5f13a)

- `bot/discord_transport.py`: `buttons()` writes `custom_id=cfq:<item id>:<letter>`. `Router.on_interaction` splits the id off with `rpartition(":")` (the old `cfq:<letter>` gives no id) and passes `question=` on the `Answer`.
- `bot/sync.py`: `Answer.question` field. `Sync.handle` refuses a press whose `question` is set and is not the thread's current owner. It records nothing, sends no notify, and replies `"{question} is closed; tap an option on {owner} instead."`.
- `bot/tests/test_discord.py`: new `press` helper and two new tests. Two pinned custom_id assertions now expect the new form.
- `bot/tests/test_sync.py`: `reused()` takes `**fields` for the follow-up. Two new tests.

## Tests

- Unit tests with discord.py 2.4.0 (installed with `uv pip --target /tmp/implementer-ENG-180/pylib`, used through PYTHONPATH): `python3 -m unittest discover -s bot/tests` ran 131, OK, 0 skipped.
- `commands.unit` through run.sh (no discord locally): ran 131, OK, 40 skipped.
- Invariants the tests encode:
  - A press on an earlier item's button in a thread handed over to a follow-up records nothing on either item and tells the owner which item is current. Tests: `test_discord.py:test_followed_items_button_is_refused_and_the_followups_button_records` and `test_sync.py:test_press_on_the_followed_items_button_is_refused`.
  - The follow-up's own button still records. Test: the same discord test, at :259.
  - A legacy `cfq:<letter>` press, or an Answer with no question id, answers the thread's current item. Tests: `test_discord.py:test_button_without_a_question_id_answers_the_threads_current_item` and `test_sync.py:test_press_without_a_question_id_answers_the_threads_current_item`.
- No acceptance spec was added or edited in this pass.

## Pre-existing tests edited

- `bot/tests/test_discord.py:test_post_names_thread_and_adds_a_button_per_option` (on main): the ids assertion changed from `[BUTTON + "A", BUTTON + "B"]` to `[f"{BUTTON}{qid}:A", f"{BUTTON}{qid}:B"]`. Allowed by Rework 2 fix 1, which changes the button custom_id format this assertion pins.
- `bot/tests/test_discord.py:test_followup_reopens_the_archived_thread_and_asks_there` (added on this branch earlier): the same change, with `qb`.
- `bot/tests/test_sync.py:reused` (helper added on this branch): gains `**fields`, which it passes to the follow-up's `add`. Existing callers pass none, so their behavior is unchanged.
- `test_button_press_records_the_option_text` and `test_expired_button_press_is_still_recorded` are untouched. They still press `BUTTON + "A"`, which is now the legacy form.

## Doc claims (comments added or changed)

- `bot/discord_transport.py:BUTTON` "custom_id prefix; \"<question id>:<option letter>\" follows". True per `buttons()`, `custom_id=f"{BUTTON}{item.id}:{k}"`.
- `bot/discord_transport.py:Router.on_interaction` "older buttons carry no id". True: `cfq:<letter>` has no `:` after the prefix, so `rpartition` gives an empty id, which becomes `None`.
- `bot/sync.py:Answer.question` "item id a pressed button carries; None on buttons without one". True per `on_interaction`, `question=question or None`.
- `bot/sync.py:Sync.handle` "a button left from an earlier item". This is the only case where an id is set and differs from the owner: `Sync.threads` maps the thread to a different item.

## Pinned outputs

none

## Bug regression

The ticket's regression test (criterion 1, `test_followup_is_posted_into_the_followed_items_thread`) was recorded in an earlier pass (ENG-180-implementer-5.md). This pass is a fix on the branch's own new behavior and has no base regression of its own. The base behavior of the new tests (no refusal, legacy ids) is reproduced as mutations below.

## Mutation checks

- Ran in the `mutate-ENG-180` scratch (`checkout.sh scratch ... mutate-ENG-180 <branch> <branch>`, at de5f13a; the task checkout had no uncommitted state to copy).
- Provisioning: discord.py 2.4.0 under `/tmp/implementer-ENG-180/pylib` through PYTHONPATH, outside both checkouts. There is no codegen or acceptanceSetup.
- Each break was reset with `git checkout -- <file>` and then `git diff --exit-code`. The driver script is `/tmp/implementer-ENG-180/mut.py`.
- `tree-record.sh` on the task checkout, before and after: empty status listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`. The two match.

| Item | Break | Failing assertion | Alternative substituted |
|------|-------|-------------------|-------------------------|
| test_discord.py:160 assertion | discord_transport.py:51 `custom_id=BUTTON + k` | test_discord.py:160 | base form (legacy ids) |
| test_discord.py:227 test / :239 assertion | the same | test_discord.py:239 | base form |
| test_discord.py:248 test (claim: refused) / :256 assertion | sync.py:230 `if False:` (no refusal) | test_discord.py:256 | base behavior |
| :256 (choice: refuse, not answer the named item) | sync.py:230 `qid = answer.question or qid` and then no refusal | test_discord.py:256 | answer the item the button names |
| test_discord.py:257 assertion | sync.py:231, inside the refusal branch, records `set_answer(answer.question, "x")` before the reply | test_discord.py:257 | records the earlier item while still replying |
| test_discord.py:248 claim (the follow-up's button records) / :259 assertion | discord_transport.py:174 `option=cid[len(BUTTON):]` (letter not split) | test_discord.py:259 | |
| test_discord.py:261 test / :267 assertion | discord_transport.py:171, `if not question: return` added before the handle | test_discord.py:267 | ignore a press without an id |
| test_sync.py:348 test / :351 assertion | sync.py:230 `if False:` | test_sync.py:351 | base behavior |
| :351 (choice) | sync.py:230 `qid = answer.question or qid` and then no refusal | test_sync.py:351 | answer the item the button names |
| test_sync.py:352 assertion | sync.py:231, refusal branch records the earlier item | test_sync.py:352 | |
| test_sync.py:354 test / :357 assertion | sync.py:230 `if answer.option and answer.question != qid:` | test_sync.py:357 | refuse any press without an id |

The remaining items `mutation-items.sh` prints (124 lines against origin/main) come from earlier passes. This pass did not add or change them; only `reused()` gained a pass-through `**fields`. Their mutation table is in `ENG-180-implementer-5.md`, and line numbers have shifted since then. I did not rerun them in this pass.

## Codegen, build, lint

- `codegen` and `build`: not set.
- `lint` (through run.sh): passed.

## Invariant check

- No owner answer is lost: upheld. A text reply carries no question id and behaves as before. A legacy button press behaves as before. The follow-up's own button records. Only a press whose id names a non-owner item is refused, and the reply tells the owner to answer the current item. Before this change, that press was recorded as the follow-up's answer for the wrong letter.
- Custom_id length is about 12 characters, well under Discord's 100-character limit.
- State upgrades are never skipped: no board, state, or REPO.md format change in this pass. The bot state file is unchanged, and the button id lives only on Discord.
- The other listed invariants (rules agreeing across agents, merging gated, plugin paths portable) are untouched: no prose changed in this pass.

## Unverified assumptions added

- none. The tests fake `interaction.data["custom_id"]`, which the existing button tests already rely on.

## Out-of-scope findings

- The `tap` command in `bot/fake.py` builds an Answer with no question id, so the terminal driver cannot reproduce a stale-button press. It is not needed by the ticket.

## Verdict
verdict: needs_review
tip: de5f13ac6812528f779b6c623607f4d6e2b76cd4
