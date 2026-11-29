# ENG-180 implementer report

- Ticket: ENG-180 (Bug, high risk), first pass (Re-spec 1 scope; no branch existed)
- Branch: `eng-180-board-followup-same-thread`, base `origin/main` at 7992c246c2b59631c9cc89128da1e7709697f17f
- Tip: ff6a96db20d62cf4c118371774127ba003a751ad (one commit)
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-180-board-followup-same-thread
- Own-commit check: skipped. The checkout did not exist before the `checkout.sh task` call.

## Files touched

- `bot/sync.py`: adds `Transport.post_into`. Adds `Sync.own` (thread ownership taken from the board, replacing `setdefault`; a changed owner drops `settled`), `Sync.followed`, and `Sync.post`, which holds the reuse path, the withdrawn branch on reuse, the fallback to a new thread, and the existing new-thread path. `reconcile` now resolves owners first and settles only for an owner. Module docstring updated.
- `bot/discord_transport.py`: `post_into` reopens an archived thread and asks there. The first-message send moves into `ask`, shared with `post`. A `NotFound` thread returns False.
- `bot/fake.py`: `FakeTransport.post_into` records `(thread, item id)` in `into` and returns False for a thread in `deleted`. Shared `show` output line.
- `bot/board.py`: `followup` added to `FIELD_ORDER` before `thread`. `check_fields` (used by `add` and `set_fields`) rejects anything but `Q<digits>`. The module docstring does not list fields, so it is unchanged.
- `bot/tests/test_sync.py`: 12 new tests plus the helpers `answered`, `delete`, `fresh`.
- `bot/tests/test_board.py`: 1 new test.
- `bot/tests/test_discord.py`: 2 new `DiscordTest` tests.
- `templates/QUESTIONS.md`: a two-line `followup: Q<m>` entry in the item shape, before `thread`.
- `templates/REPO.md`: `stateVersion: 13`.
- `migrations/013-board-followup.sh`: new (`required: no`, `unattended: yes`). 013 is the next number above 012, the highest at the base.
- `tests/acceptance/test_board_followup_migration.py`: new spec for the migration.
- `tests/acceptance/test_pass_driver_migration.py`: no longer pins this ticket's number (see Pre-existing tests edited).
- `commands/manage.md`: Filing step gains the add-with-`followup`-before-delete rule. The start-of-mode bullet's "which closes its thread" now names the exception.
- `docs/guide.md`: the close paragraph in Answering questions from Discord.
- Ticket file: the Unverified assumptions field was extended (see below).

## Tests run

- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 127 run, 0 failed, 38 skipped. The skips are the discord.py-dependent classes; discord.py is not installed (REPO.md Tooling gaps) and pip is not available.
- `test_discord.DiscordTest` with a local stand-in `discord` package on PYTHONPATH (/tmp/claude/implementer-ENG-180/stub, never in the checkout): 12 run, 12 pass. That covers the 10 existing tests and the 2 new ones. The real discord.py run happens in CI only.
- Acceptance spec files I added or edited, each run alone under `timeout` from `tests/acceptance` (`commands.acceptanceSetup` is empty):
  - `tests/acceptance/test_board_followup_migration.py`: `timeout 200 python3 -m unittest test_board_followup_migration` gave 5 run, OK.
  - `tests/acceptance/test_pass_driver_migration.py`: `timeout 200 python3 -m unittest test_pass_driver_migration` gave 5 run, OK.
  - Also run, not edited: `timeout 200 python3 -m unittest test_task_clones_migration.MigrationFiles` gave OK (`stateVersion` equals the highest migration number).
- Invariants the tests encode:
  - A follow-up is asked in the thread its named item owns, with no new thread.
  - A thread has one owner, resolved from the board in either file order and whatever the state file holds.
  - Only the owner's outside answer archives or announces in the thread.
  - Replies in a reused thread answer the follow-up.
  - A thread closes only once no live item holds it, and closes once.
  - A second follow-up of one item gets its own thread.
  - When the follow-up is withdrawn on the reuse path, the thread stays with its previous owner (and stays archived when that owner had settled it).
  - A follow-up whose named item has a closed, unknown, never-posted, or vanished thread gets a new thread.
  - `followup` must be one `Q<digits>` id and sits before `thread`.
  - The migration is idempotent and leaves byte-identical any board that already has the field or lacks the shape block.

## Pre-existing tests edited

- `tests/acceptance/test_pass_driver_migration.py:test_listing_headers_and_template`:
  - The exact pending-list equality became `assertIn` of the 012 line.
  - `stateVersion: 12` became `>= 12`.
  - Allowed by the ticket's Scope "Existing tests" rule for tests that pin the template's `stateVersion` or the pending list.
- No other pre-existing test changed. All pre-existing `bot/tests` assertions are unchanged and pass.

## Doc claims

- `bot/sync.py` docstring, "each thread no live item holds gets closed": true per the end-of-`reconcile` sweep (`live` = thread fields of the re-read board).
- `bot/sync.py` docstring, "An item with `followup: Q<n>` is posted into the thread Q<n> owns, when it owns an open one, and takes that thread over, so deleting Q<n> does not close it; a thread closes once no live item holds it.": true per `Sync.followed`, `Sync.post` (rebind) and the sweep.
- `bot/sync.py` docstring, "the thread stays mapped until the manager deletes the item or a follow-up takes it": true per `Sync.post` rebind and `Sync.own`.
- `Transport.post_into` docstring, "Posts the item's question into an existing thread, reopening it when archived; False when the thread is gone.": true per `DiscordTransport.post_into` (edit `archived=False`, `NotFound` returns False) and `FakeTransport.post_into`.
- `Sync.own` docstring: "Maps each thread on the board to its owner: of the items carrying it, the one no other names in followup. When that leaves none or several, the current owner stays if it is one of them, else the first. A changed owner drops the thread's settled mark." True per `Sync.own`. "The first" means the first of the free items, else the first holder.
- `Sync.followed` docstring, "The open thread the item named in followup owns, or None.": true; `Sync.threads` holds only open threads, because the sweep deletes closed ones.
- `templates/QUESTIONS.md`: "followup: Q<m> (optional; the item this one continues: the bot posts this item in Q<m>'s thread and keeps the thread open until this item closes)". Uses the ticket's wording. True per `Sync.post` and the sweep when Q<m> owns an open thread; otherwise the item gets a new thread.
- `commands/manage.md` Filing: "When routing an owner answer files a follow-up question to the owner, add it with `followup=<id of the answered item>` before you `$B delete` the answered item: the bot posts it in that item's Discord thread and keeps the thread open. The bot reconciles on every board write, so a delete it reconciles first closes the thread and the follow-up gets a new one." True per `Sync.watch` (reconciles on each board change), the sweep, and `test_followup_of_an_item_closed_or_never_posted_gets_a_new_thread` [closed].
- `commands/manage.md` start-of-mode: "`$B delete <id>`, which closes its thread unless a follow-up filed with `followup=<id>` took it over (Filing)". True per the sweep and the rebind.
- `docs/guide.md`: "When your answer leads to a follow-up question, the manager files it with `followup: Qn` and the bot asks it in Qn's thread while that thread is open, so the conversation stays in one place. When the manager deletes an answered item from the board and no follow-up has taken its thread, the bot posts "Qn is closed" in the thread, archives it, ...". True per the code above.
- Comments:
  - `bot/sync.py`: "deleted while posting; the thread stays with its owner".
  - `bot/tests/test_discord.py`: "deleted outside the bot; fetch_channel finds nothing", which explains the `None` channel entry.
  - The test-table column comments.
  - The moved owner-mention comment in `DiscordTransport.ask` is unchanged.

## Pinned outputs

None. The ticket pins no engine output.

## Bug regression at base

- Test: `bot/tests/test_sync.py` `SyncTest.test_followup_is_posted_into_the_followed_items_thread`.
- Base: 7992c246c2b59631c9cc89128da1e7709697f17f, in scratch `regress-ENG-180`, which was removed afterwards.
- Command: `cd bot/tests && timeout 120 python3 -m unittest test_sync.SyncTest.test_followup_is_posted_into_the_followed_items_thread`
- Failed at `test_sync.py:272` `self.assertEqual(list(self.t.posts), ["1001"])` with `['1001', '1002'] != ['1001']`. That is the follow-up opening a new thread, which is the bug.

## Mutation checks

The checks ran in scratch `mutate-ENG-180`, a checkout of the task branch at ff6a96d. The task checkout was clean, so nothing was copied in.

- `tree-record.sh` before: empty status listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`.
- `tree-record.sh` after: empty status listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`. They match.
- Provisioning: none needed (stdlib only; `codegen` and `acceptanceSetup` are empty). The discord stand-in sits at PYTHONPATH /tmp/claude/implementer-ENG-180/stub.
- Driver: /tmp/claude/implementer-ENG-180/mutate.py. It applies one break, runs that one test, records the test-file line in each failing traceback, then runs `git checkout -- <file>` and checks that `git status --porcelain` is clean.
- A first run reused stale `__pycache__` when a break kept a file's size the same, so its results were discarded. The reported run deletes the scratch `__pycache__` and sets `PYTHONDONTWRITEBYTECODE=1`.
- Line numbers below are from `mutation-items.sh` run after the last edit.
- Abbreviations: S = `bot/sync.py`, B = `bot/board.py`, D = `bot/discord_transport.py`, G = `migrations/013-board-followup.sh`.

| item | break | failed at |
|---|---|---|
| test_board.py:153 test | B FIELD_ORDER `"thread", "followup"` | test_board.py:158 |
| test_board.py:158 | same | test_board.py:158 |
| test_board.py:160 | B set_fields `item.fields = new` (unordered) | test_board.py:160 |
| test_board.py:162 | B set_fields `elif k != "followup": new.pop` (empty does not delete) | test_board.py:162 |
| test_board.py:164 row '118' | B `QID = r"Q?\d+"` | test_board.py:165 [bad='118'] |
| row 'Q118 ' | B `fullmatch(value.strip())` | test_board.py:165 [bad='Q118 '] |
| row 'q118' | B `re.I` | test_board.py:165 [bad='q118'] |
| row 'Q' | B `r"Q\d*"` | test_board.py:165 [bad='Q'] |
| row 'Q1,Q2' | B accepts a comma list of ids (alternative: list of ids, not one id) | test_board.py:165 [bad='Q1,Q2'] |
| row 'Q1x' | B `r"Q\d+\w*"` | test_board.py:165 [bad='Q1x'] |
| test_board.py:165 | B add keeps the old newline-only check | test_board.py:165 (all rows) |
| test_board.py:167 | B set_fields keeps the old newline-only check | test_board.py:167 (all rows) |
| test_board.py:169 | B set_fields validates after applying the change | test_board.py:169 |
| test_discord.py:227 test | D drop `edit(archived=False)` | test_discord.py:235 |
| test_discord.py:231 | S settle skips `transport.close` | test_discord.py:231 |
| test_discord.py:235 | D drop `edit(archived=False)` | test_discord.py:235 |
| test_discord.py:237 | D post_into sends without the owner mention | test_discord.py:237 |
| test_discord.py:238 | D post_into `users=[]` | test_discord.py:238 |
| test_discord.py:239 | D post_into sends an empty View | test_discord.py:239 |
| test_discord.py:240 | D post_into renames the thread to the follow-up (alternative: rename, not keep the name) | test_discord.py:240 |
| test_discord.py:242 test | D `NotFound` returns True | test_discord.py:248 |
| test_discord.py:248 | same | test_discord.py:248 |
| test_sync.py:258 | S handle never writes (`outcome = "set"`) | test_sync.py:258 |
| test_sync.py:268 test | S `followed` returns None (base behavior: new thread) | test_sync.py:272 |
| test_sync.py:272 | same | test_sync.py:272 |
| test_sync.py:273 | S reuse path skips `post_into` | test_sync.py:273 |
| test_sync.py:274 | S reuse path skips the board write | test_sync.py:274 |
| test_sync.py:275 | S reuse path skips the rebind | test_sync.py:275 |
| test_sync.py:277 test, row "reconciled before the delete" | S `followed` returns None (base) | test_sync.py:288 [reconciled before the delete] |
| row "deleted before the reconcile" | S `followed` requires the named item still on the board (alternative) | test_sync.py:288 [deleted before the reconcile] |
| test_sync.py:288 | S `followed` returns None | test_sync.py:288 |
| test_sync.py:289 | S reuse posts "<old> is closed." on handover | test_sync.py:289 (both rows) |
| test_sync.py:291 test, row closed | S sweep keeps the mapping (`del self.threads[...]` dropped) | test_sync.py:326 [closed] |
| row never posted | S `followed` defaults to the newest thread | test_sync.py:326 [never posted] |
| row thread gone | S ignores the `post_into` result | test_sync.py:327 [thread gone] |
| row unknown id | S `followed` defaults to the newest thread | test_sync.py:326 [unknown id] |
| test_sync.py:296 | S sweep `if False` | test_sync.py:296 [closed] |
| test_sync.py:297 | S `close` never records `closed` | test_sync.py:297 [closed] |
| test_sync.py:305 | S drop the answered-before-posting skip | test_sync.py:305 [never posted] |
| test_sync.py:326 | S sweep keeps the mapping | test_sync.py:326 [closed] |
| test_sync.py:327 | S ignores the `post_into` result | test_sync.py:327 [thread gone] |
| test_sync.py:328 | S new-thread path skips mapping | test_sync.py:328 [never posted] |
| test_sync.py:330 test | S reuse path skips the rebind | test_sync.py:335 |
| test_sync.py:335 | same | test_sync.py:335 |
| test_sync.py:337 test | S `followed` returns None | test_sync.py:347 |
| test_sync.py:347 | same | test_sync.py:347 |
| test_sync.py:352 ("once") | S sweep keeps the mapping (closes again) | test_sync.py:352 |
| test_sync.py:354 test ("neither reposts") | S reuse path skips the board write | test_sync.py:362 |
| test_sync.py:362 | same | test_sync.py:362 |
| test_sync.py:363 ("nor loses its missed reply") | S `start` drops the `missed` loop | test_sync.py:363 |
| test_sync.py:365 test | S rebind keeps `settled` | test_sync.py:376 |
| test_sync.py:370 | S settle skips `transport.close` | test_sync.py:370 |
| test_sync.py:373 | S `followed` returns None | test_sync.py:373 |
| test_sync.py:376 | S rebind keeps `settled` | test_sync.py:376 |
| test_sync.py:378 test | S settle for every holder (no owner guard) | test_sync.py:386 |
| test_sync.py:386 | same | test_sync.py:386 |
| test_sync.py:387 | S rebind keeps `settled` | test_sync.py:387 |
| test_sync.py:389 test, row same reconcile | S reuse path skips the rebind | test_sync.py:399 [same reconcile] |
| row later reconcile | S `own` gives the thread to the named item (alternative: followed item owns) | test_sync.py:399 [later reconcile] |
| test_sync.py:399 | S `followed` returns None | test_sync.py:399 (both rows) |
| test_sync.py:400 | S fallback path skips mapping for follow-ups | test_sync.py:400 (both rows) |
| test_sync.py:402 test ("from the board, not the state file") | S `own` = `current or first holder` (alternative: state or first seen keeps it; base `setdefault`) | test_sync.py:422 (3 rows) |
| rows followup/followed, followup/None, followed/followed, followed/None | S non-owner holder treated as unposted | test_sync.py:421 (each row) |
| row followup/None (own check) | S `own` gives the thread to the named item | test_sync.py:422 [followup, None] |
| test_sync.py:421 | S non-owner holder treated as unposted | test_sync.py:421 |
| test_sync.py:422 | S `own` = `current or first holder` | test_sync.py:422 |
| test_sync.py:423 | S `start` handles missed replies before reconcile (alternative order) | test_sync.py:423 (all rows) |
| test_sync.py:426 test, row settled=False | S withdrawn notice always via `close` | test_sync.py:448 [settled=False] |
| row settled=True | S withdrawn notice always via `reply` | test_sync.py:448 [settled=True] |
| test_sync.py:446 | S rebind before the board write | test_sync.py:446 (both rows) |
| test_sync.py:448 | S notice always via `reply` / always via `close` | test_sync.py:448 |
| test_sync.py:449 | S drop the withdrawn notice | test_sync.py:449 [settled=False] |
| test_sync.py:452 | S sweep `if False` | test_sync.py:452 [settled=True] (settled=False row errors on the same line: `closed` empty) |
| test_board_followup_migration.py:44 | G `sys.exit(1)` at the end | test_board_followup_migration.py:44 (via test_no_projects_exits_zero) |
| :47 test | G insert after `thread` | :52 |
| :52 | same | :52 |
| :53 | G drop the "added" line | :53 |
| :56 (second run) | G drop the already-documented check | :56 |
| :58 test / :63 | G no thread line: skip instead of appending | :63 |
| :65 test | G drop the already-documented check | :74 |
| :74 | G drop the item-heading stop (shape found inside an item) | :74 |
| :75 | G drop the "already documented" line | :75 |
| :76 | G drop the "no item-shape block" line | :76 |
| :78 test | G `sys.exit(1)` at the end | :44 |
| :81 test / :89 | G rename the migration off the `NNN-` pattern | :89 |
| :90 | G `required: yes` | :90 |
| :93 | G drop `# required: no` | :93 |
| :94 | G drop `# unattended: yes` | :94 |
| test_pass_driver_migration.py:117 | 012 header `required: yes` | test_pass_driver_migration.py:117 |
| test_pass_driver_migration.py:124 | templates/REPO.md `stateVersion: 11` | test_pass_driver_migration.py:124 |

Assertions deleted or merged because no break could fail them alone:

- The board round-trip render equality, which cannot fail because raw text is re-rendered. It was merged into the field-order and value check at :158.
- The vanished-thread `len(sent)` check.
- The `notified` list in the reply test.
- `threads` after the delete-order rows.
- The chain's separate `into` and `posts` checks, merged into :347.
- Qc's thread field and the reply check in the second-follow-up test (:400 covers the mapping).
- The withdrawn `posts` check.
- The migration's template precondition and the duplicate in-an-item stdout check.
- A "deleted" row (thread purged by the bot). A purged thread is no longer mapped, so it behaves exactly like the "closed" row; the "thread gone" row covers a mapped thread that no longer exists.

## Codegen, build, lint

- codegen and build: not set in REPO.md.
- lint (`commands.lint`, shellcheck present): clean.
- Gap: the real discord.py `DiscordTest` run happens only in CI. Locally it ran against the stand-in package.

## Invariant check

- State upgrades are never skipped: upheld. The board format gains `followup`; migration 013 is added and `templates/REPO.md` `stateVersion: 13` equals the highest migration number. 013 must be renumbered on a rebase if another ticket takes 013 first; the file, `stateVersion`, and `test_board_followup_migration.py` (which reads the number from the file name) move together.
- No owner answer is lost: upheld. Replies in a reused thread route to the owner (`Sync.threads`). Ownership is rebuilt from the board before `missed` runs in `start`. `set_answer` still guards a thread mismatch.
- Rules agree across agents: upheld. The manage.md Filing rule matches the template line and the guide. Grep of agents/, commands/, pipelines/, references/, docs/, README.md, templates/ and bot/*.py found no other "deleting an answered item closes its thread" statement.
- Merging stays gated / Plugin paths stay portable: upheld. The added manage.md lines touch neither.

## Unverified assumptions added to the ticket

- A fetched `discord.Thread` reports `archived`. Faked by `FakeThread.archived` in `bot/tests/test_discord.py`.
- `fetch_channel` raises `discord.NotFound` for a thread deleted outside the bot, so the follow-up falls back to a new thread. Faked by `FakeClient.fetch_channel`.

## Out-of-scope findings

- `bot/sync.py` `Sync.close` records `closed` only when `delete_after` is set, so with `DISCORD_DELETE_CLOSED_HOURS=never` nothing is in `Sync.closed`. This change does not depend on it: a closed thread leaves `Sync.threads`.
- A `reply` to a thread deleted outside the bot (`DiscordTransport.reply`) is not guarded against `NotFound`, unlike `close`. It is pre-existing and not reached by the new paths except the withdrawn notice on a thread whose `post_into` just succeeded.

## Verdict
verdict: needs_review
tip: ff6a96db20d62cf4c118371774127ba003a751ad
