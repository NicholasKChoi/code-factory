# ENG-180 review 6

- Branch `eng-180-board-followup-same-thread`, tip ff6a96db20d62cf4c118371774127ba003a751ad (one commit on `origin/main` 7992c24; `origin/main` has since moved to 8665120, a CLAUDE.md-only change, and still has 012 as its highest migration, so 013 stands).
- Full review (first review of this branch). Scratch: `worktrees/review-eng-180-board-followup-same-thread`.
- UI inspection: not run. `commands.preview` is empty and the diff has no browser UI.

## Blocking findings

1. `bot/tests/test_sync.py:366` - convention - Three test blocks the diff adds repeat the same four-line setup: an item is posted, answered outside Discord with "net" from "terminal", and reconciled. The blocks are at `:366-369` (`test_followup_of_a_settled_thread_is_announced_when_answered_outside`), `:379-382` (`test_followed_item_answered_outside_stays_quiet_after_the_rebind`) and `:431-434` (the `settled=True` branch of `test_followup_withdrawn_while_posting_leaves_the_thread_to_its_owner`). The Bar treats repeated setup in three or more added blocks as blocking (common.md Tests). Direction: add `async def settled(self)` beside `answered` at `:253`. It adds an item, reconciles, records `set_answer(b, qa, "net", "terminal")`, reconciles again, and returns the id. Then call `qa = await self.settled()` at the three sites. Keep the answer text "net": the settled test's `:376` depends on Qb's outside answer matching the old settled mark.
2. `bot/tests/test_sync.py:269` - convention - Four test blocks the diff adds open with the same three-line setup: `qa = await self.answered()`, then `qb = self.add("Net of what?", followup=qa)`, then `await self.sync.reconcile()`. The blocks are at `:269-271`, `:331-333`, `:338-340` and `:355-357`. Same rule as finding 1. Direction: add `async def reused(self)` beside `answered`. It does those three steps and returns `(qa, qb)`. Use `qa, qb = await self.reused()` in `test_followup_is_posted_into_the_followed_items_thread`, `test_reply_in_a_reused_thread_answers_the_followup`, `test_last_followup_in_a_chain_closes_the_thread_once` and `test_restart_neither_reposts_a_followup_nor_loses_its_missed_reply`. Do not change any assertion.

No other blocking finding. I found no defect in the code itself (sync.py, discord_transport.py, fake.py, board.py, the migration) or in the prose.

## Acceptance criteria

1. Pass. `test_followup_is_posted_into_the_followed_items_thread` (`test_sync.py:268`) checks four things: no second thread (`:272`), `into == [("1001", qb)]`, Qb's `thread` field, and `threads == {"1001": qb}`. The implementer's base run failed at `:272` with `['1001', '1002'] != ['1001']`, which is the bug's own assertion.
2. Pass. `test_deleting_the_followed_item_keeps_the_thread_open` has one subTest row per order, asserting `posts == ["1001"]` and `closed == []` after two reconciles. The third case is the `closed` row of `test_followup_of_an_item_closed_or_never_posted_gets_a_new_thread`: Qb gets 1002 and `into == []`.
3. Pass. `test_reply_in_a_reused_thread_answers_the_followup` (`:330`): Qa's answer stays "net" and Qb's becomes "of tax". If the thread still mapped to Qa, Qa's answer would be overwritten.
4. Pass. In `:291`, the rows closed, never posted, thread gone and unknown id each assert `into == []`, that Qb's thread is 1002, and that 1002 maps to Qb. `followed` reads `Sync.threads`, and the end-of-reconcile sweep removes closed threads from it (`sync.py:196-200`).
5. Pass. `test_last_followup_in_a_chain_closes_the_thread_once` (`:337`) builds a chain of three items on one thread, and the thread closes exactly once across two reconciles (`:352`).
6. Pass. `test_restart_neither_reposts_a_followup_nor_loses_its_missed_reply` (`:354`): the new Sync posts nothing, and the missed reply reaches Qb.
7. Pass. `test_followup_of_a_settled_thread_is_announced_when_answered_outside` (`:365`). The rebind drops `settled` (`sync.py:170`), so Qb's identical outside answer "net" is still announced.
8. Pass. `test_followed_item_answered_outside_stays_quiet_after_the_rebind` (`:378`): after three reconciles `closed` holds only Qa's first announcement, and the saved `settled` is empty. Settle runs only for the owner (`sync.py:189-190`).
9. Pass. `test_second_followup_of_one_item_gets_its_own_thread` (`:389`) covers the same-reconcile and later-reconcile rows: `into` has only Qb, and the mapping is `{1001: qb, 1002: qc}`. The test sends no reply. Routing is `self.threads.get(answer.thread)` (`sync.py:227`), so the mapping assertion decides where a reply goes, and criterion 3's test covers that routing.
10. Pass. `test_thread_owner_comes_from_the_board_not_the_state_file` (`:402`) runs 4 rows: either file order, with the state file mapping the thread to the followed item or holding none. After `start` the thread maps to the follow-up, nothing is reposted, and the missed reply goes to the follow-up. The base `setdefault` alternative fails 3 of the rows, and the `followup/None` row fails under the "named item owns" alternative (implementer's record).
11. Pass. `test_followup_withdrawn_while_posting_leaves_the_thread_to_its_owner` (`:426`), with `settled` False and True: the mapping stays with Qa, the notice is a reply when the thread was not settled and a re-archiving close when it was, and the thread closes once Qa is deleted.
12. Pass. `test_followup_takes_one_question_id_and_sits_before_thread` (`test_board.py:153`) covers the accepted form on add and set, the position before `thread` after a re-render, empty deleting the field, six rejected forms (`118` among them) on both add and set, and validation running before the change is applied.
13. Pass. `tests/acceptance/test_board_followup_migration.py` covers four cases: insert once, a second run changes nothing, byte-identical boards with the field, without the shape, or with the shape inside an item, and pending at one version below. `stateVersion: 13` equals the highest migration (`ls migrations`). No test pins 13 as the last migration: both migration tests use `assertIn` on the pending list. I also ran the migration twice on a copy of this repo's real engine board. The first run inserted the two lines before `thread:`, and the second printed "followup already documented".
14. Pass. Prose, read against the code:
    - `templates/QUESTIONS.md:46-47` lists `followup`.
    - `commands/manage.md:590-594` (Filing) says once to add with `followup=<answered id>` before `$B delete`. The board CLI's `add` takes arbitrary `key=value` pairs (`board.py:359-367`).
    - `manage.md:611-612`, `docs/guide.md:435-438` and the `bot/sync.py:3-10` docstring each name the follow-up exception.
    - Searching `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `README.md`, `templates/` and `bot/*.py` found no remaining statement that every deleted answered item closes its thread.
15. Pass. The only pre-existing test edited is `tests/acceptance/test_pass_driver_migration.py:test_listing_headers_and_template`: the pending list now uses `assertIn`, and `stateVersion` is checked as `>= 12`. Scope's rule for tests that pin `stateVersion` or the pending list allows both changes, and the implementer listed the edit. No pre-existing `bot/tests` assertion changed.
16. Pass. See Invariants below.

## Invariants touched

- **State upgrades are never skipped**: holds. The board format gains a field. The diff adds migration `013-board-followup.sh` (`required: no`, `unattended: yes` within its first five lines, idempotent, items and `next:` untouched) and sets `templates/REPO.md` `stateVersion: 13`.
- **No owner answer is lost**: holds.
  - A reply in a reused thread routes through `Sync.threads` to the owner. `set_answer`'s thread guard passes because Qb's `thread` equals the reply's thread.
  - On restart, `own` rebuilds ownership from the board before `missed` runs (`start` calls `reconcile` first).
  - The withdrawn branch on the reuse path keeps the mapping, so Qa's replies still land.
  - Non-blocking note 1 covers stale option buttons.
- **Rules agree across agents**: holds. manage.md Filing, the manage.md start-of-mode bullet, the template line and guide.md state the same rule. No agent or pipeline files or deletes board items itself (grep of `board.py`/`$B delete` in `agents/`, `pipelines/`, `references/`).
- **Merging stays gated**: holds. The manage.md lines add no gh call.
- **Plugin paths stay portable**: holds. The added prose has no paths.

## Correctness walk (no findings)

- **`Sync.own`**: the only free holder wins. When none or several are free, the current owner is kept if it holds the thread, else the first free holder, else the first holder. A changed owner drops `settled`. Self-references, cycles and duplicate holders all resolve deterministically, and dict iteration order is insertion order (guaranteed).
- **Reuse order**:
  1. `post_into`.
  2. The board write.
  3. The rebind and settled drop.
  4. The save at the end of the reconcile.

  This matches Scope. The withdrawn branch notifies with `transport.close` (not `Sync.close`) when the thread was settled, so the thread is re-archived without being queued for deletion while Qa still owns it. That is correct.
- **`DiscordTransport.post_into`**: a `NotFound` from `fetch_channel` gives False, and the caller then falls back to a new thread. An archived thread is reopened before the send, and the thread name is unchanged.
- **`board.check_fields`**: validates every value before it is applied, in both `add` and `set_fields`. Empty `followup` on `set` keeps the existing delete-field behavior.

## Mutation record check

I ran `mutation-items.sh` on `origin/main` for the task checkout. It printed 84 items, and every one has a row in `ENG-180-implementer-5.md` Mutation checks whose failing `file:line` is the item's own line (or, for a test item, one of that test's own assertions). Notes on three rows:
- `test_board_followup_migration.py:78` fails at `:44`, the assertion inside the test's `migrate` helper. That is the test's only check.
- `test_sync.py:452` for the `settled=False` row is an IndexError on the same line.
- Every subTest row is matched by a row-labelled break.

The Bug base run is recorded at `test_sync.py:272`, the assertion that names the bug. Breaks against the rejected alternatives are recorded for:
- state or first-seen ownership, the base `setdefault`;
- the followed item keeping the thread;
- a comma list of ids;
- renaming the thread;
- `missed` running before `reconcile`.

I ran no mutations myself.

## Linter

`commands.lint` (with shellcheck present) is clean, exit 0. `commands.unit` is also clean: 127 tests run, OK, 38 skipped (discord.py is not installed locally; REPO.md Tooling gaps).

## Bot reconciliation

REPO.md has no `reviewBot` block. Skipped.

## Conventions

- The migration follows `migrations/012-pass-driver.sh:1-20`: header contract, usage check, python heredoc, tmp file plus `copymode` plus `os.replace`.
- The acceptance spec follows `tests/acceptance/test_pass_driver_migration.py:1-45`: a `template_lines` split, `mkdtemp` with `addCleanup`, and `PLUGIN_ROOT`/`TIMEOUT` from `fixture`.
- `bot/tests/test_board.py:153` follows the subTest table style of `Edit` (`:150` and above).
- The new Discord tests use the existing `posted()` helper (`test_discord.py:145`).
- The only departures are findings 1 and 2.

## Non-blocking notes

1. **Stale option buttons.** After a handover, Qa's earlier message in the reused thread still carries live option buttons (`View(timeout=None)`, custom_id `cfq:<letter>` with no question id). A late tap on one routes through `Router.owner_of` to Qb and records Qb's option with that letter (`sync.py:232-233`), or an empty text when Qb has no such letter. The ticket's Scope does not address it. Possible follow-ups: put the question id into `custom_id`, or strip the old view on handover. BACKLOG candidate.
2. **Line length.** `bot/sync.py:10` grew past the module's usual 100-column wrap; the line was already long at the base. Re-wrap when the line is next touched.
3. **Constant table column.** In `test_followup_of_an_item_closed_or_never_posted_gets_a_new_thread` (`test_sync.py:317-319`), the "new thread's id" column is "1002" in every row. It could be a constant.
4. **Template wording.** The template line "keeps the thread open until this item closes" is the ticket's wording. A later follow-up of this item keeps the thread open beyond that. This is not a contradiction, because the line describes this item's own effect.
5. **Real discord.py not run.** The real `DiscordTest` run (discord.py) happens only in CI. Locally the implementer ran it against a stand-in package, and I did not run it.

## Coverage

- Reviewed:
  - `bot/board.py`, `bot/discord_transport.py`, `bot/fake.py`, `bot/sync.py` (the whole file);
  - `bot/tests/test_board.py`, `bot/tests/test_discord.py` (the fakes and the new tests), `bot/tests/test_sync.py` (helpers and all new tests);
  - `commands/manage.md` (Filing, start-of-mode, Owner answers), `docs/guide.md`, `templates/QUESTIONS.md`, `templates/REPO.md`;
  - `migrations/013-board-followup.sh` against `commands/upgrade.md` Writing a migration, `tests/acceptance/test_board_followup_migration.py`, `tests/acceptance/test_pass_driver_migration.py`.
- REPO.md Review checklist: Every diff, Bot, Scripts (the migration's header and exit codes; it runs no git command and has no destructive step beyond an atomic replace) and Engine prompts were all applied. The Hook section does not apply.
- Not reviewable here: a live Discord run (unverified assumptions about reopening an archived thread and `fetch_channel` NotFound). These are faked in tests and recorded on the ticket.

## Required fixes

- [ ] bot/tests/test_sync.py:366 - Add `async def settled(self)` beside `answered`. It adds an item, reconciles, records `board.set_answer(b, qa, "net", "terminal")` through `board.update`, reconciles, and returns the id. Replace the repeated four-line setup at `:366-369`, `:379-382` and `:431-434` with `qa = await self.settled()`. Keep the answer "net" and change no assertion.
- [ ] bot/tests/test_sync.py:269 - Add `async def reused(self)` beside `answered`. It runs `qa = await self.answered()`, `qb = self.add("Net of what?", followup=qa)` and `await self.sync.reconcile()`, and returns `(qa, qb)`. Replace the repeated setup at `:269-271`, `:331-333`, `:338-340` and `:355-357` with `qa, qb = await self.reused()`. Change no assertion.

## Verdict
verdict: REQUEST_CHANGES
tip: ff6a96db20d62cf4c118371774127ba003a751ad
text-only: no
