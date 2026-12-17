# Tech-lead gate: batch ENG-226-ENG-226

## Decision

No blockers, no untested hotspots. Pushed `eng-226-bot-drive-end-post` and opened the draft PR.

- https://github.com/NicholasKChoi/code-factory/pull/329 - base `main` - new - head 9bc865052cb4686a0073251aa589670df651ec8f

## Merge risk
**high** - an external side effect a revert does not undo (owner pings posted to the Discord channel), and new concurrency (`summarize` runs in a worker thread beside the bot's event loop).

## Review focus
- [`bot/run.py:561-581`](https://github.com/NicholasKChoi/code-factory/pull/329/files#diff-e116a9529b3c2ba96294bdd8198e505ef23fbe6e156a2f595429e685366b727cR561-R581) - a wrong quiet, superseded, or sticky-interrupted decision either spams the owner with an old crash after every later drive, or silently drops the notice of a real crash - check that the record is set only after a successful post and that `interrupted` stays true until the log reads `ended` - pinned by [`tests/acceptance/test_drive_end_sweep.py`: test_another_drives_lock_never_reposts_a_crash_and_a_superseded_log_never_posts_one](https://github.com/NicholasKChoi/code-factory/pull/329/files#diff-3b468986682946c6ea5a76a967f68fd698383f0215e6c30646a36a980c65ec99R316-R342) and [`tests/acceptance/test_drive_end_sweep.py`: test_a_failed_post_keeps_the_record_and_the_next_sweep_posts_once](https://github.com/NicholasKChoi/code-factory/pull/329/files#diff-3b468986682946c6ea5a76a967f68fd698383f0215e6c30646a36a980c65ec99R377-R383)
- [`bot/run.py:610-616`](https://github.com/NicholasKChoi/code-factory/pull/329/files#diff-e116a9529b3c2ba96294bdd8198e505ef23fbe6e156a2f595429e685366b727cR610-R616) - an exception escaping the sweep would end the request loop, so drive requests from Discord stop being taken and the `bot.alive` heartbeat goes stale - check the sweep sits in its own `try` after `take_request` and a missing transport is caught there - pinned by [`tests/acceptance/test_drive_end_sweep.py`: test_a_failing_sweep_and_a_project_without_a_transport_still_take_every_request](https://github.com/NicholasKChoi/code-factory/pull/329/files#diff-3b468986682946c6ea5a76a967f68fd698383f0215e6c30646a36a980c65ec99R409-R423)
- [`bot/run.py:568`](https://github.com/NicholasKChoi/code-factory/pull/329/files#diff-e116a9529b3c2ba96294bdd8198e505ef23fbe6e156a2f595429e685366b727cR568) - `summarize` runs `lock.sh status`, which waits on a shared mutex; on the event loop thread it would freeze Discord handling and acknowledgments - check it stays in `asyncio.to_thread` - pinned by [`tests/acceptance/test_drive_end_sweep.py`: test_summarize_runs_off_the_event_loop](https://github.com/NicholasKChoi/code-factory/pull/329/files#diff-3b468986682946c6ea5a76a967f68fd698383f0215e6c30646a36a980c65ec99R425-R429)

## Reviewed

- Range: f0f3f8999136cfa79d710e14ca5d253ca4ddb023...9bc865052cb4686a0073251aa589670df651ec8f (11 commits, all ENG-226).
- Files: bot/run.py, bot/discord_transport.py, bot/fake.py, docs/guide.md, bot/tests/test_discord.py, tests/acceptance/test_drive_end_sweep.py.
- LoC: +877/-20 total; reviewable +293/-19 (tests excluded).
- Invariants checked: No owner answer is lost (board sync runs in its own `watch` tasks; the sweep is in its own try in `request_loop`), Merging stays gated (no gh calls), State upgrades never skipped (no template, migration, or factory state file touched; `drive-notices.json` is bot-only per-user state), Plugin paths stay portable (no agents/commands touched). No open question answered (PROJECT.md has none). No contract break: `request_loop`'s new parameters are optional; `start_board` now returns its transport, and its only caller is `start_up`.
- Stack check: single member on `main`; every commit ahead of the merge base is this task's.

## Non-blocking notes

- `scripts/drive-end.py` `live_drive_lock` runs `lock.sh status` with no timeout, and `lock.sh` takes `flock` on the per-user `manager.mutex` with no bound (scripts/lock.sh:163-164). The bot's own lock reads bound this at `LOCK_READ_TIMEOUT` (bot/run.py `lock_sh`), but the new `await asyncio.to_thread(drive_end.summarize, ...)` (bot/run.py:568) has no bound. A mutex holder that never releases would stall `request_loop` for good: no drive requests taken, `bot.alive` not rewritten. Board sync is unaffected. No production producer of a stuck holder is cited, so this is a note. Suggested follow-up: give the `lock.sh` call in drive-end a timeout, or wrap the `to_thread` in `asyncio.wait_for`.
- A log recorded sticky-interrupted but never `ended` gets `summarize` on every sweep (every 5 s), and each run spawns `lock.sh status`, which takes the shared mutex. These logs build up and are never retired: this state dir already holds 12 drive logs with no `ended` line across its projects, so after deploy that is about 12 `lock.sh` spawns per 5 s, rising with each crash. Not a correctness bug, but there is avoidable load and contention with managers' lock calls. Suggested follow-up (BACKLOG): read the lock status once per project per sweep, or stop resweeping a superseded log already recorded interrupted.
- `drive_end = load_drive_end()` runs at import of bot/run.py, so a broken or missing `scripts/drive-end.py` stops the whole bot from starting, board sync included. Both files ship together, so the risk is low.
- `NoticeRecord.drop_missing` only prunes served projects' folders, so entries for a project the bot no longer serves stay in `drive-notices.json` for good. Minor growth.
- The ticket names no GitHub issue, so the body has no `Fixes`/`Refs` line.

## Verdict
verdict: OPENED
pr: ENG-226 329 9bc865052cb4686a0073251aa589670df651ec8f new
