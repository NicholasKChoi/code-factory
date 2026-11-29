# Tech-lead gate: batch ENG-180-ENG-180

## Decision

NEEDS_HUMAN_REVIEW (no PRs opened). One blocker: a correctness bug in the thread-reuse path that
records a wrong owner answer. Nothing was pushed. No PR exists for `eng-180-board-followup-same-thread`.

## Blockers

- bot/sync.py:225-232 (with bot/discord_transport.py:157-172 and bot/sync.py:175) - correctness /
  No owner answer is lost - what: when the follow-up Qb takes over Qa's thread, Qa's first message in
  that thread still has its option buttons. They are created with `discord.ui.View(timeout=None)`
  and `custom_id = "cfq:" + letter` in `buttons()`, and nothing removes them. Producer:
  `DiscordTransport.on_interaction` (bot/discord_transport.py) sends every press in the thread as
  `Answer(thread, "", owner, option=letter)`. `Sync.handle` looks up the item only by thread
  (`self.threads.get(answer.thread)`, now Qb) and then turns the letter into text using **Qb's**
  options (`options(item)` at :232). So if the owner taps "A) gross" on Qa's old message (to revise
  Qa, or by mistake on a phone, since it sits just above Qb's buttons), the bot records
  "A) <Qb's option A>" as Qb's answer and replies "Recorded for Qb". The manager then routes that
  wrong answer. When Qb has no option with that letter, the press records nothing, and the owner's
  intended Qa revision is silently lost. Before this change the thread mapped to one item for its
  whole life, so a press always answered the item whose message carried the button. - why a human
  must decide: the fix changes the Discord UI, and the ticket puts "a Discord UI change" out of
  scope. Fixing it means either changing the button contract (persistent custom_ids already posted
  in live threads) or editing earlier messages. The owner should choose. - direction: either (a) put
  the question id in the custom_id (`cfq:<Qid>:<letter>`, still accepting the old `cfq:<letter>`
  form) and have `Sync.handle` refuse a press whose id is not the thread's current owner ("Qa is
  closed; tap an option on Qb"), or (b) strip the view from the followed item's message when
  `Sync.post` rebinds the thread (needs the message id stored), plus a test in
  bot/tests/test_discord.py that presses Qa's button after the rebind and asserts Qb's answer is
  unchanged.

No untested hotspots beyond the blocker. The other Review focus candidates are pinned:
- bot/sync.py:134-155 `Sync.own` (thread owner chosen from the board regardless of file order or
  state file) is pinned by bot/tests/test_sync.py `test_thread_owner_comes_from_the_board_not_the_state_file`
  (asserts `sync.threads == {"1001": followup}`, no repost, and that the missed reply lands on the follow-up).
- bot/sync.py:161-177 `Sync.post` withdrawn branch on the reuse path is pinned by
  `test_followup_withdrawn_while_posting_leaves_the_thread_to_its_owner` (asserts the mapping stays
  on Qa, that the reply or close notice matches the settled state, and that the thread closes once Qa goes).
- Settled-mark handling is pinned by `test_followed_item_answered_outside_stays_quiet_after_the_rebind`
  and `test_followup_of_a_settled_thread_is_announced_when_answered_outside`.

## Merge risk (for the PR once unblocked)

**high**: bot/sync.py is a `criticalPaths` file (whole file), this changes which item a Discord
thread's replies answer (the No owner answer is lost invariant), and it adds a board field with
migration 013.

## What I reviewed

- Range: `7992c246c2b59631c9cc89128da1e7709697f17f...e065efb4276ead02b43a1b0643b67926fb05cde2`
  (4 commits: ff6a96d, 5ab67c0, 36fb966, e065efb), base `origin/main`.
- 15 files, +622/-28: bot/sync.py, bot/discord_transport.py, bot/fake.py, bot/board.py,
  migrations/013-board-followup.sh, templates/QUESTIONS.md, templates/REPO.md, commands/manage.md,
  docs/guide.md, and tests (bot/tests/test_sync.py, test_board.py, test_discord.py,
  tests/acceptance/test_board_followup_cli.py, test_board_followup_migration.py,
  test_pass_driver_migration.py). About 160 LoC of hand-written logic, not counting tests and the
  migration's 64 lines.
- Invariants checked: State upgrades are never skipped (migration 013 plus `stateVersion: 13`;
  origin/main's highest migration is still 012, so the number is free); Rules agree across agents
  (manage.md Filing and the "closes its thread" clause, docs/guide.md, the template, and the
  sync.py docstring agree); Merging stays gated and Plugin paths stay portable (not touched);
  No owner answer is lost (the blocker above).

## Non-blocking notes

- origin/main has moved past the merge base (it now includes commands/manage.md and docs/guide.md
  edits). The branch will need a rebase before merge, and migration 013 should be checked against
  any migration that lands first.
- `DiscordTransport.post_into` catches only `discord.NotFound`. A `Forbidden` from
  `t.edit(archived=False)` (a thread a moderator locked) propagates out of `reconcile`, the same way
  a failing `transport.post` already does. No new failure class.
- Scratch checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/tech-lead-ENG-180-ENG-180 (removed after this report).

## Verdict
verdict: NEEDS_HUMAN_REVIEW
