# ENG-226 implementer report (Re-spec 3 pass)

- Ticket: ENG-226 (The bot posts a drive's end to the owner on Discord), risk high
- Branch: `eng-226-bot-drive-end-post`, base `origin/main` (f0f3f89, unchanged since the last pass)
- Tip: 3a36308a64b40f4fe09ee0552fce3a7956fd6889 (three new commits on top of 1883f12: 68e71fd, 7dcf1c3, 3a36308)
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-226-bot-drive-end-post
- `checkout.sh task` reused the checkout at 1883f12. The checkout has no `origin/eng-226-bot-drive-end-post` ref, so there was no pre-call record. The tip did not change, so no own-commit check applied.
- Re-spec 3 says the work at 1883f12 still stands. This pass adds only what that section lists: the recording change in `drive_end_sweep` (`state_of` and the superseded check), the new acceptance case, the `drive_end_sweep` docstring, and the guide sentence.

## Files touched (this pass)

- `bot/run.py`:
  - `state_of(end, seen, superseded)` keeps `interrupted` true once it is recorded, and sets it for a superseded log.
  - `drive_end_sweep` marks a log superseded when it reads `running` and is not the last one in the name-ordered listing. A superseded log never posts.
  - The `drive_end_sweep` docstring and the module docstring state both rules.
- `docs/guide.md`: the silence sentence in "Answering questions from Discord" is narrowed. A stop or cap end and a usage-limit pause are no longer listed as silent. The superseded-log rule is added.
- `tests/acceptance/test_drive_end_sweep.py`:
  - The driver gets a `lock` action that runs `lock.sh acquire|release` as a `drive-` owner.
  - New test `PostTest.test_another_drives_lock_never_reposts_a_crash_and_a_superseded_log_never_posts_one`.

Files from earlier passes, unchanged in this one: `bot/discord_transport.py`, `bot/fake.py`, `bot/tests/test_discord.py`.

## Tests

- The acceptance spec ran alone at the tip with `bash run.sh <checkout> "timeout 500 python3 -m unittest discover -s tests/acceptance -p test_drive_end_sweep.py"` (`commands.acceptanceSetup` is empty). Result: 19 tests, OK, none skipped.
- The new case covers the Re-spec 3 criterion and runs four projects in one bot run (start time now-250 s):
  - **posted before another drive**: the log is posted as interrupted on sweep 1. A drive lock is then held for sweeps 2-3, during which the log reads `running`, and released before sweep 4, after which it reads `interrupted` again. It posts once in total.
  - **superseded and older than the start**: a newer log exists and the lock is held from sweep 1. The log posts nothing, before or after the release.
  - **superseded and newer than the start** (the after-start baseline): the same setup, with the same result.
  - **newest at the start**: there is no newer log and the lock is held from sweep 1. The log posts once after the release.
  - A control assertion (A:335) checks that this log was recorded `running` (not interrupted) while the lock was held, so the lock really takes effect.
- The new case uses the real `lock.sh` and `drive-end.py`. It fakes nothing new.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 160 ran, OK, 63 skipped. The skips are discord.py tests, a gap REPO.md Tooling gaps names; CI installs discord.py.
- Invariants encoded:
  - An interrupted notice is posted at most once per log, whatever later drives do to its `running` read.
  - A log a newer drive log follows is never posted as interrupted from a `running` read.
  - The newest log's crash still posts.
- The invariants from the earlier passes still hold.

## Pre-existing tests edited

- None in this pass. The earlier pass's `StartupTest` edits stand (report 7).

## Doc claims

- `bot/run.py` module docstring: "Logs last written before the bot started are recorded without a post, and so is a log that reads running while a newer drive log follows it."
  - Made true by `drive_end_sweep`: `quiet` at run.py:566, `superseded = end.end == "running" and path != paths[-1]` at :572, the post guard `if not (quiet or superseded)` at :573, and `record.set` at :580.
- `drive_end_sweep` docstring:
  - "A log recorded interrupted stays recorded so": `state_of` at run.py:450, `... or seen["interrupted"]`.
  - "drive-end reads a log without an ended line as running while any drive of the project holds the lock": `scripts/drive-end.py` `end_of`. A log at most 120 s old reads `running`; an older one reads `running` when `live_drive_lock` finds a `drive-` owner.
  - "so a later drive would otherwise make an old crash post again": `news_for_owner` at run.py:457, which posts on `interrupted` when the record holds `interrupted: false`.
  - "A log followed by a newer drive log is superseded ...; one that reads running posts nothing and is recorded interrupted": run.py:572, :573, and :580, with `state_of` at :450.
- `docs/guide.md`: "It stays silent when a drive yields to an interactive session, ends other than at a stop or cap with nothing new on the board, or is still running other than at a usage-limit pause, and for drive logs last written before the bot started."
  - Made true by the drive-end `notify` table (`owner_needed`) and by `quiet` at run.py:566.
  - The clause "for drive logs last written before the bot started" is kept from the prior text, as Re-spec 3 directs. It holds for the log's state at start; a later change to that log, such as a new pause or the newest log reading `interrupted`, still posts, as the new test's "newest at the start" row shows.
- `docs/guide.md`: "A drive log followed by a newer drive's log is not posted while that newer drive runs, and once the bot has read it in that time with the newer log present, it is never posted as interrupted."
  - "Not posted while that drive runs": the drive holds the lock, so `end_of` gives `running`. A superseded `running` log never posts (run.py:573). Before the newer log exists, a `running` read posts only on pause growth, and a crashed log gains no pause lines.
  - "Never posted as interrupted": the read records `interrupted: true` (state_of), which then sticks.

## Pinned outputs

None. The ticket pins no engine output.

## Mutation checks

The table is built from `at 68e71fdca0afd21f420b3d68d013a9d0f074b93f a71c0553226b58b6`.

I then deleted one assertion that no break could fail on its own: `result["records"]["6"][logs[name]]["interrupted"]` in the new test (commit 7dcf1c3). I re-ran the list at that commit: `at 7dcf1c3961aa0b1bd5f3cdd7a571932687ceb61e 53e76f5f6c8a0203`. Every break below ran against 7dcf1c3, and the line numbers are from that listing.

At the final tip: `at 3a36308a64b40f4fe09ee0552fce3a7956fd6889 53e76f5f6c8a0203`. The hash is the same as at 7dcf1c3; the last commit touches only docstring and guide wording and keeps the `bot/run.py` line count.

Every acceptance item's line moved, because the driver grew by 11 lines and the new test sits before `test_two_projects...`. The code under break also changed. So I re-ran every break for every item, the old ones included:
- All 95 breaks ran in the scratch `mutate-ENG-226`, created at 7dcf1c3 with `checkout.sh scratch "$PROJECT_DIR" mutate-ENG-226 eng-226-bot-drive-end-post eng-226-bot-drive-end-post`.
- The task tree was clean, so nothing needed copying.
- Provisioning: none beyond the stdlib. The discord unit tests used a stand-in `discord` package on `PYTHONPATH` (`/tmp/implementer-ENG-226-11/stub2`: MagicMock plus real `AllowedMentions`, `Object`, and `NotFound`), with `PYTHONDONTWRITEBYTECODE=1`.
- Each break was applied by `/tmp/implementer-ENG-226-11/mutate.py` from `breaks.json`. Six breaks were rewritten for the changed `if not (quiet or superseded)` and `state_of(end, seen or UNSEEN, superseded)` lines, and N1-N6 were added.
- One test ran per break (acceptance: `python3 -m unittest discover -s tests/acceptance -p test_drive_end_sweep.py -k <test>`; unit: `python3 -m unittest test_discord.<Class>.<test>`). After each, `git checkout -- <file>` and `git diff --exit-code`.

`tree-record.sh` on the task checkout:
- Before the scratch: empty listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`.
- After `checkout.sh remove`: empty listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`.
- The two match.

Paths: R = `bot/run.py`, T = `bot/discord_transport.py`, F = `bot/fake.py`, A = `tests/acceptance/test_drive_end_sweep.py`, D = `bot/tests/test_discord.py`. R line numbers are at the tip.

| item | break (file:line, change) | rejected alternative (for a stated choice) | failing assertion |
|------|---------------------------|---------------------------------------------|-------------------|
| A:231 assertion (bot exits as expected) | R:57 DRIVE_END -> `drive-end-missing.py` (import fails) | | A:231 |
| A:249 test | R:573 drop `quiet` from the post guard | | A:258 [first] |
| A:249 claim "recorded" | R:580 record only when not quiet | | A:259 [first] |
| A:249 claim "silently" | R:573 drop `quiet` from the post guard | post old logs too | A:258 [first] |
| A:249 claim "a restart posts nothing" | R:417 `load` returns `{}` | restart without the saved record | A:258 [restart] |
| A:256 row first | R:573 drop `quiet` from the post guard | | A:258 [first] |
| A:256 row restart | R:417 `return {}` | | A:258 [restart] |
| A:258 assertion | R:573 drop `quiet` from the post guard | | A:258 [first] |
| A:259 assertion | R:580 record only when not quiet | | A:259 [first] |
| A:260 assertion | R:451 `"ended": False` | | A:260 [first] |
| A:264 test | R:566 `quiet = seen is None` (start time ignored) | | A:279 [stop] |
| A:264 claim "each end after the start posts" | R:566 `quiet = seen is None` | compare nothing with the start time | A:279 [stop], [interrupted], [drain] |
| A:264 claim "once" | R:457 `or end.end == "interrupted"` | | A:279 [interrupted] |
| A:264 claim "only the ones the owner needs" | R:459 `return turned` | post every end, ignoring `notify` | A:279 [yield with new items] |
| A:277 row stop | R:469 `return "ended"` | | A:281 [stop] |
| A:277 row interrupted | R:457 `or end.end == "interrupted"` | | A:279 [interrupted] |
| A:277 row yield with new items | R:459 `return turned` | | A:279 [yield with new items] |
| A:277 row drain with new items | R:469 else -> `"finished"` | | A:281 [drain with new items] |
| A:277 row running without a pause | R:459 `... or end.end == "running"` | | A:279 [running without a pause] |
| A:279 assertion | R:566 `quiet = seen is None` | | A:279 [stop] |
| A:281 assertion | R:469 `return "ended"` | | A:281 [stop] |
| A:283 test | R:458 drop the `pauses` term | | A:290 |
| A:283 claim "each pause posts once" | R:458 `or end.pauses > 0 and seen["pauses"] == 0` | post only the first pause | A:292 |
| A:283 claim "with its own time" | R:573 insert: set `end.reason` from the log's first `paused until` line | time from an earlier pause line | A:290 |
| A:283 claim "a non-pause running log posts nothing" | R:459 `return turned` | ignore `notify` | A:296 |
| A:290 assertion | R:573 first-pause-line reason (above) | | A:290 |
| A:292 assertion | R:458 `or end.pauses > 0 and seen["pauses"] == 0` | | A:292 |
| A:295 assertion | R:451 `"pauses": end.pauses if end.notify else 0` | | A:295 |
| A:296 assertion | R:459 `return turned` | | A:296 |
| A:298 test | R:456 `... and not seen["interrupted"]` | | A:310 [stop] |
| A:298 claim "posts again" | R:456 `... and not seen["ended"] and not seen["interrupted"]` | the first post stands | A:310 [stop] |
| A:298 claim "only when its end notifies" | R:459 `return (end.notify or end.cls == "yield") and turned` | post a non-notifying end | A:310 [yield] |
| A:308 row stop | R:456 `and not seen["interrupted"]` | | A:310 [stop] |
| A:308 row yield | R:459 `(end.notify or end.cls == "yield")` | | A:310 [yield] |
| A:308 row drain without new items | R:459 `(end.notify or end.cls == "drained")` | | A:310 [drain without new items] |
| A:310 assertion | R:456 `and not seen["interrupted"]` | | A:310 [stop] |
| A:311 assertion | R:469 `return "stopped"` | | A:311 [stop], [yield], [drain] |
| A:313 assertion | R:469 `return "ended"` | | A:313 [stop] |
| A:314 assertion | R:451 `"ended": end.end == "ended" and end.notify` | | A:314 [yield], [drain] |
| A:316 test (new) | R:450 `interrupted = end.end == "interrupted" or superseded` (not sticky; the 1883f12 behavior) | | A:340 [posted before another drive] |
| A:316 claim row "another drive's lock never reposts a crash" | R:450 drop `or seen["interrupted"]` | `interrupted` true exactly when the end is `interrupted` | A:340 [posted before another drive] |
| A:316 claim row "a superseded log never posts one" | R:572 `superseded = False` | no superseded rule | A:340 [superseded and older than the start], [superseded and newer than the start] |
| A:334 assertion | R:566 `os.stat(path + "x")` (every read fails) | | A:334 |
| A:335 assertion | R:572 `superseded = end.end == "running"` | every running log treated as superseded, not only one followed by a newer log | A:335 |
| A:338 row posted before another drive | R:450 drop `or seen["interrupted"]` | | A:340 [posted before another drive] |
| A:338 row superseded and older than the start | R:572 `superseded = False` | | A:340 [superseded and older than the start] |
| A:338 row superseded and newer than the start | R:572 `superseded = False` | | A:340 [superseded and newer than the start] |
| A:338 row newest at the start | R:457 `... and not seen["interrupted"] and seen is UNSEEN` (post `interrupted` only for a log not yet recorded) | | A:340 [newest at the start] |
| A:340 assertion | R:572 `superseded = False` | | A:340 [superseded and older than the start] |
| A:342 assertion | R:471 `return "crashed"` | | A:342 [posted before another drive], [newest at the start] |
| A:344 test | R:613 `next(iter(transports.values()))` | | A:349 |
| A:344 claim "one message each" | R:613 first project's transport for all | | A:349 |
| A:344 claim "under their own title" | R:463 regex `Questionz` | | A:351 |
| A:349 assertion | R:613 `next(iter(transports.values()))` | | A:349 |
| A:351 assertion | R:463 regex `Questionz` (heading ignored) | | A:351 |
| A:352 assertion | R:464 fallback `"Questions"` instead of the folder name | | A:352 |
| A:356 test | R:570 add `record.set(path, {"ended": True, ...})` on failure | | A:366 |
| A:356 claim "posts nothing" | R:570 add `await transport.post_message("a drive log could not be read")` | post on a failed read | A:368 |
| A:356 claim "keeps the record" | R:570 mark ended on failure | mark the log seen | A:366 |
| A:356 claim "posts once when it reads" | R:456 `turned = ((False)` | | A:368 |
| A:366 assertion | R:570 mark ended on failure | | A:366 |
| A:368 assertion | R:456 `turned = ((False)` | | A:368 |
| A:369 assertion | R:571 `continue` -> `return` | end the sweep on a failed log | A:369 |
| A:373 row DriveEndError | R:570 log only when not DriveEndError | | A:374 [DriveEndError] |
| A:373 row other | R:570 log only DriveEndError | catch only DriveEndError | A:374 [other] |
| A:374 assertion | R:570 log only when not DriveEndError | | A:374 [DriveEndError] |
| A:375 assertion | R:570 record UNSEEN for a new log on DriveEndError | | A:375 [DriveEndError]; the not-DriveEndError variant fails A:375 [other] |
| A:377 test | R:573 `record.set` moved before the post | | A:382 |
| A:377 claim "keeps the record" | R:573 record before post | update the record before a successful post | A:382 |
| A:377 claim "the next sweep posts once" | R:579 `continue` after the post (no record) | | A:383 |
| A:381 assertion | R:577 `log.exception` -> `pass` | | A:381 |
| A:382 assertion | R:573 record before post | | A:382 |
| A:383 assertion | R:579 `continue` after the post | | A:383 |
| A:385 test | R:446 add `self.entries = {}` after a failed write | | A:390 |
| A:385 claim "posts once" | R:446 `self.entries = {}` | drop the in-memory state when the write fails | A:390 |
| A:385 claim "logs the failure once" | R:431 save unconditionally | | A:391 |
| A:390 assertion | R:446 `self.entries = {}` | | A:390 |
| A:391 assertion | R:431 save unconditionally | | A:391 |
| A:393 test | R:428 `gone = []` | | A:406 |
| A:393 claim "a deleted log loses its entry" | R:428 `gone = []` | | A:406 |
| A:393 claim "an unlistable folder keeps its entries" | R:559 `return` -> `names = []` | treat an unlistable folder as empty | A:406 |
| A:403 assertion | R:558 `log.warning` -> `pass` | | A:403 |
| A:405 assertion | R:580 record only when not quiet | | A:405 |
| A:406 assertion | R:428 `gone = []` | | A:406 |
| A:407 assertion | R:573 `if True:` (post every log) | | A:407 |
| A:409 test | R:616 add `break` after the log | | A:417 |
| A:409 claim "a failing sweep ... still take every request" | R:607 run the sweep before `take_request` in the same `try` | sweep outside its own try | A:419 |
| A:409 claim "a project without a transport" | R:610 skip silently when the project is not in transports | | A:423 |
| A:417 assertion | R:616 `break` after the log | | A:417 |
| A:419 assertion | R:607 sweep before `take_request` in one `try` | | A:419 |
| A:421 assertion | R:616 set a flag, raise after the project loop | | A:421 |
| A:422 assertion | R:616 `log.exception` -> `pass` | | A:422 |
| A:423 assertion | R:610 `if record is None or project not in transports: continue` | | A:423 |
| A:425 test, and claim "summarize runs off the event loop" | R:568 `end = drive_end.summarize(path, board)` | summarize on the event loop thread | A:429 |
| A:429 assertion | R:568 direct call | | A:429 |
| A:431 test, and claim "runs no sweep" | R:610 when record is None, build a record, `{project: None}`, start 0 and sweep | | A:435 |
| A:435 assertion | same | | A:435 |
| A:439 test | R:505 answered before open | | A:454 |
| A:439 claim "new items" | R:504 missing id rendered as `Q9 (gone)` | | A:454 |
| A:439 claim "open first" | R:505 answered before open | | A:454 |
| A:439 claim "then open handoffs" | R:506 handoff list -> `[]` | | A:454 |
| A:439 claim "open handoffs" | R:506-507 drop `and boardlib.is_open(i)` | | A:454 |
| A:439 claim "each once" | R:506 drop `i.id not in new and` | | A:454 |
| A:454 assertion | R:505 answered before open; also R:511 URL for an item without a thread fails here | | A:454 |
| A:462 assertion | R:535 `if True else head` (section always shown) | | A:462 |
| A:464 test, and claim "counted in a closing line" | R:534 `more = []` | | A:475 |
| A:471 assertion | R:527 `budget = TEXT_MAX` | budget ignoring the mention | A:471 |
| A:472 assertion | R:535 header kept only when every item fits | | A:472 |
| A:475 assertion | R:534 `more = []` | | A:475 |
| A:476 assertion | R:534 `len(lines) - n + 1` | | A:476 |
| A:478 test | R:488 `if True: return text` (no cut) | | A:488 |
| A:478 claim "cut to the cap" | R:488 no cut | | A:488 [long reason], [long title] |
| A:478 claim "keeping the mention" | F:71 record `text` without the mention | | A:489 [long reason], [long title] |
| A:483 row long reason | R:488 cut the title to `…` first | title cut before the reason | A:489 [long reason] |
| A:483 row long title | R:497 keep the title's tail: `title[len(title) - keep:]` | | A:489 [long title] |
| A:488 assertion | R:488 no cut | | A:488 |
| A:489 assertion | R:488 title cut first | | A:489 [long reason] |
| A:490 assertion | R:491 `- 11` (over-cut) | | A:490 [long reason] |
| A:491 assertion | R:493 `reason[:keep + 1]` (no `…`) | | A:491 [long reason] |
| A:495 test, and claim "whatever tmpdir is" | R:387 `tempfile.gettempdir()` | record under TMPDIR | A:504 |
| A:495 claim "lives in the per-user state dir" | R:417 `return {}` (record not shared) | | A:505 |
| A:504 assertion | R:387 `gettempdir()` | | A:504 |
| A:505 assertion | R:417 `return {}` | | A:505 |
| A:507 test, and its assertion A:513 | R:53 fallback to a fixed `/tmp` path instead of `~/.local/state` | wrong fallback when XDG_STATE_HOME is empty | A:513 |
| A:516 test | R:436 insert `open(self.path, "w").close()` before the temp write | write the record in place | A:533 |
| A:516 claim "is logged" | R:412 warning -> `pass` | | A:527 [not json] |
| A:516 claim "without a crash" | R:411 catch only `OSError` (ValueError escapes) | | A:231 [not json] |
| A:516 claim "an interrupted write keeps the old file" | R:436 truncate first | | A:533 |
| A:522 row not json | R:412 warning -> `pass` | | A:527 [not json] |
| A:522 row wrong shape | R:414 check only `isinstance(entries, dict)` | | A:527 [wrong shape] |
| A:527 assertion | R:412 warning -> `pass` | | A:527 [not json] |
| A:533 assertion | R:436 truncate first | | A:533 |
| D:176 test, and claim "goes to the channel" | T:113 post into a new thread made by `create_thread` | a thread, not the channel | D:180 |
| D:176 claim "pinging only the owner" | T:82 users also hold `Object(id=1)` | | D:182 |
| D:180 assertion | T:113 send `text` without the mention | | D:180 |
| D:182 assertion | T:82 extra user | | D:182 |
| D:183 assertion | T:82 `everyone=True` | | D:183 |
| D:184 assertion | T:82 `roles=True` | | D:184 |
| D:185 assertion | T:118 `{self.channel_id}` instead of the guild id | | D:185 |
| D:627 assertion | R:638 key by board path | | D:627 (failing=None, write_alive, slash) |
| D:629 assertion | R:627 `time.monotonic()` | | D:629 |
| D:630 assertion | R:641 `record={}` | | D:630 |
| D:631 assertion | R:641 `NoticeRecord(<gettempdir>/drive-notices.json)` | | D:631 |
| D:633 test | R:638 later board wins | | D:652 |
| D:633 claim "first board's transport" | R:638 `transports[dirname] = ...` (last wins) | last board wins | D:652 |
| D:633 claim "project dir" (unresolved) | R:638 key `os.path.normpath(dirname)` | resolved key | D:652 |
| D:651 assertion | R:638 call `start_board` once per dir | | D:651 |
| D:652 assertion | R:638 last wins | | D:652 |

## Codegen, build, lint

- `codegen` and `build` are not set in REPO.md.
- `lint` (the REPO.md command, through run.sh) exited 0 at 7dcf1c3. It covers bash -n, py_compile, shellcheck (present at /usr/bin/shellcheck), allow-coverage, load-budget, and migration-check.
- The last commit changes only docstring and guide prose. `py_compile bot/run.py` passed on it, and the spec re-ran OK at the tip.
- `unit`: 160 OK, 63 skipped (discord.py missing; Tooling gaps).
- I did not run the whole acceptance suite; that run belongs to acceptance-test.
- `git diff --stat origin/main` shows only the six ticket files. No tool-made changes needed reverting.
- No process I started is still running. The test's drive locks are files in the scratch state dir, and `ScratchCase` removes them.

## Invariant check

- Merging stays gated: upheld. The bot still loads `drive-end.py` by path and calls no `gh`.
- No owner answer is lost (`bot/**`): upheld. The change is inside `drive_end_sweep`, which still runs after `take_request` under its own `try`. Request taking, the heartbeat, and board sync are untouched.
- Per-user state: unchanged. The record shape is still `{"ended", "interrupted", "pauses"}`, so no migration is needed.
- The `drive_end_sweep` signature, the record shape, and `drive-end.py` are unchanged, as Re-spec 3 requires.

## Unverified assumptions added

None. The new case drives the real `lock.sh` and `drive-end.py`.

## Defects fixed in code this ticket adds or changes

- `bot/run.py` `state_of` / `drive_end_sweep`: a crash already posted as interrupted posted again after a later drive held and then released the lock. A bot restart during a drive also posted every older crashed log once. Both are covered by A:316, the rows at A:338.

## Out-of-scope findings

- `bot/tests/test_discord.py` `StartupTest` (already in report 7): `run.STATE_DIR` is bound when `run` is imported, before `isolate` sets `XDG_STATE_HOME`. So `start_up`'s `NoticeRecord` reads the owner's real `~/.local/state/code-factory/drive-notices.json`. The B79 break output in this pass showed that path. It only reads; nothing writes there.

## Verdict
verdict: needs_review
tip: 3a36308a64b40f4fe09ee0552fce3a7956fd6889
