# ENG-226 implementer report

- Ticket: ENG-226 (The bot posts a drive's end to the owner on Discord), risk high
- Branch: `eng-226-bot-drive-end-post`, base `origin/main` (f0f3f89, holds ENG-225 and ENG-223)
- Tip: 1883f12211160920510cc7f75a92b398ada030b1
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-226-bot-drive-end-post
- The checkout did not exist before the `checkout.sh task` call, so no pre-call record or own-commit check applied.

## Files touched

- `bot/run.py`: loads `scripts/drive-end.py` by path, adds `NoticeRecord`, `drive_end_sweep`, the notice text helpers (`board_title`, `what_happened`, `notice_reason`, `notice_head`, `waiting_lines`, `drive_notice`), and new optional `request_loop` parameters (`transports`, `started`, `record`). `start_up` takes the start time, builds the transport map and the record. `main`'s `start_board` returns its transport. Docstrings updated.
- `bot/discord_transport.py`: adds `mention`, `owner_only()` (shared by `ask` and the new method), `post_message(text)`, and `thread_url(thread)`. The module docstring now covers the channel message. `render()` is untouched.
- `bot/fake.py`: `FakeTransport.mention`, `messages`, `post_message`, and `thread_url` (`https://discord.test/channels/fake/<thread>`). The header now lists channel messages.
- `bot/tests/test_discord.py`: `FakeParent` gains `guild` and `send`. New test `DiscordTest.test_post_message_goes_to_the_channel_pinging_only_the_owner`. `StartupTest` edited (below), plus a new `StartupTest.test_a_project_dir_served_by_two_boards_gets_its_first_boards_transport`.
- `docs/guide.md`: module-table rows for `run.py` and `discord_transport.py`, plus a paragraph in "Answering questions from Discord".
- `tests/acceptance/test_drive_end_sweep.py` (new): an acceptance spec. Criterion 0's preamble names the harness: "through the bot in a subprocess with a stand-in `discord` module and a fake transport ... as `tests/acceptance/test_take_request.py` does".

## Tests

- New acceptance spec, run alone: `bash run.sh <checkout> "timeout 500 python3 -m unittest discover -s tests/acceptance -p test_drive_end_sweep.py"` (`commands.acceptanceSetup` is empty). Result at the tip: 18 tests, OK, none skipped. The cases (criteria in brackets):
  - [1] Logs written before the start are recorded silently; a restart posts nothing.
  - [2] Each end after the start posts once, and only the ones that notify post (stop, interrupted, yield, drain with new items, running).
  - [3] Each pause posts once with its own time; pause then pass; a running log of a class other than pause posts nothing.
  - [4] interrupted, then ended: posts again only when the end notifies.
  - [9] Two projects post one message each under their own title.
  - [5] A summarize failure (DriveEndError or another exception) posts nothing, keeps the record, and posts once later; the other logs keep running.
  - [6] A failed post keeps the record.
  - [7] A failed record write posts once and logs once.
  - [8] A deleted log loses its entry; an unlistable folder keeps its entries.
  - [13] A raising sweep step or a missing transport still lets every request be taken, and the loop keeps going.
  - [14] summarize runs off the event loop.
  - [15] A `request_loop` call with only the old arguments runs no sweep.
  - [10] List order, URLs, deduplication, a missing id, an item without a thread, no empty section.
  - [10] Overflow `…and <k> more` with k checked.
  - [11] Overlong reason or title.
  - [12] The record lives in the per-user state dir whatever `TMPDIR` is (two processes, different `TMPDIR`); the `$HOME` fallback; unparseable or wrong-shape files; an interrupted write keeps the old file.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 160 ran, OK, 63 skipped. The skips are the `test_discord.py` discord.py tests, which skip because discord.py is not installed locally. REPO.md Tooling gaps names that gap; CI installs discord.py.
- Since discord.py is missing, I also ran the discord tests I added or edited, with a stand-in `discord` package on `PYTHONPATH` (`/tmp/implementer-ENG-226/stub2`: MagicMock plus real `AllowedMentions`, `Object`, and `NotFound` classes). Command: `PYTHONPATH=<stub2> python3 -m unittest test_discord.StartupTest test_discord.DiscordTest.test_post_message_goes_to_the_channel_pinging_only_the_owner test_discord.RequestLoopTest`: 33 OK. A full `test_discord` run under that stand-in gives the same 11 stand-in-only failures at the base as at the tip (slash and button tests the stand-in cannot model). This diff adds no new failure.
- Invariants these tests encode:
  - A log is posted at most once per change once a post succeeds.
  - The record changes only after a successful post or a silent record.
  - A failing summarize, post, or write never stops the loop or the other logs.
  - The sweep step's failures never stop request taking or the heartbeat.
  - The record lives under the per-user state dir, never `TMPDIR`.

## Pre-existing tests edited

- `bot/tests/test_discord.py:StartupTest.test_heartbeat_first_boot_drives_before_the_request_loop`:
  - The `start_board` stub returns a distinct transport per board.
  - The `request_loop` stub takes `**sweep` keyword arguments.
  - New assertions check the transport map, the start time, and the `NoticeRecord`.
  - Its existing call-order assertions are unchanged.
  - Allowed by the ticket's Scope "Docs and comments" paragraph and criterion 15: "every test that pins how `start_up` calls `request_loop` or what `start_board` returns gets the new expected arguments, and its `start_board` stub returns a transport per board".
- `bot/tests/test_discord.py:FakeParent` (a test stand-in, not a test) gains `guild` and `send` for the channel post.

## Doc claims

- `bot/run.py` module docstring: "After each project's request, the same sweep reads the project's drive logs (reports/drive-*.md) with scripts/drive-end.py and posts one channel message mentioning the owner when a drive stopped (other than to yield to an interactive session), paused, was interrupted, or ended with new items on the board. Logs last written before the bot started are recorded without a post. Each log's last seen state is kept in drive-notices.json beside the thread state."
  - Made true by `request_loop` (sweep after `take_request`), `drive_end_sweep` (the `fnmatch "drive-*.md"` listing and the `quiet` rule), `news_for_owner` with drive-end's `notify` table, `notices_path` (`STATE_DIR`, the same dir as `state_path`), and `post_message`.
- `NoticeRecord` docstring: "What the owner was last told of each drive log, by absolute log path, kept in path. The file is read once; a missing or unreadable one is an empty record. A change is kept in memory even when its write fails, so a failed write never makes the sweep post again."
  - Made true by `NoticeRecord.__init__` / `load` / `save`; the save `except OSError` only logs.
- `news_for_owner`: "Whether end is news the owner must hear, against what the record says they were told." (`run.py:452-457`)
- `notice_head`: "The first two notice lines within budget: the reason is cut first, then the title, each ending in "…"." (`run.py:480-495`)
- `waiting_lines`: "The items waiting on the owner, one line each: the new ones (open first, then answered), then each open handoff not among them." (`run.py:498-512`)
- `drive_notice`: "The channel notice for end, at most TEXT_MAX characters with the transport's owner mention. Items that do not fit are counted in a closing "…and <k> more" line." (`budget = TEXT_MAX - len(transport.mention)`, `run.py:525-536`)
- `drive_end_sweep` docstring (`run.py:540-545`), made true by `run.py:546-574`:
  - "Posts what the owner must hear of each of the project's drive logs (reports/drive-*.md, in name order) and records it."
  - "A log the record lacks is recorded without a post when it was last written by started (epoch seconds), else compared from UNSEEN."
  - "A log recorded as ended is not read again."
  - "A failed read or post leaves the log's entry as it was, so the next sweep retries, and the other logs still run."
  - "Entries of this project's logs that are gone are dropped, unless reports/ cannot be listed."
- `request_loop` docstring, added text: "Given a record, after each project's request it runs drive_end_sweep with the project's first board, its transport from transports (keyed by served_projects entry), and started; a failure there is logged and the sweep goes on." (`run.py:598-609`)
- `start_up` docstring: "in this order: the start time; the heartbeat, ...; the boot drives; then the request loop, appended to tasks, given each served project's transport (from its first board's start_board), the start time, and the drive notice record." (`run.py:620-634`)
- `run.py:561` comment: "A thread: summarize runs lock.sh, which must not stall the event loop." (`drive-end.py` `live_drive_lock` runs `subprocess.run` on `lock.sh`)
- `discord_transport.py` module docstring: "one thread per board item in one channel, and channel messages (post_message) for notices that belong to no item, such as a drive's end." (`post_message`, `discord_transport.py:111-114`)
- `post_message` docstring: "Sends text to the channel the threads live in, pinging only the owner." (`self.channel(self.channel_id)`, `owner_only()`)
- `bot/fake.py` header: "Prints each post, reply, close, delete, and channel message the bot makes". The `messages` comment: "channel messages, owner mention included" (`FakeTransport.post_message`).
- `docs/guide.md` table rows: `run.py` "... keeps the `bot.alive` heartbeat, and sweeps each project's drive logs to post a drive's end to the owner"; `discord_transport.py` "... a channel message for a drive's end, ...".
- `docs/guide.md` paragraph: "The bot also tells you when a drive needs you. It reads each project's drive logs every few seconds and posts one message in the channel, mentioning you, when a drive stopped (for any reason but yielding to an interactive session), was interrupted (no `ended` line more than two minutes after its last write, and no drive holds the project's lock), paused for the usage limit (one message per pause), or ended with items waiting on you. The message lists the board items filed since the drive started and any open handoff, each with its thread link. It stays silent when a drive yields to an interactive session, ends with nothing new on the board, or is still running, and for drive logs last written before the bot started. Each change is posted once; the bot records what it posted in `drive-notices.json` in its state dir, so a restart does not repeat it."
  - Made true by `REQUEST_CHECK = 5`, drive-end `OLD_SECONDS = 120` / `end_of` / `owner_needed` / `new_items`, `waiting_lines`, `NoticeRecord`, and `notices_path`.

## Pinned outputs

None. The ticket pins no engine output.

## Mutation checks

Built from: `at c47d6da2c9da8da8b384760aa758a3ccd9461648 03be150d24c5b055`. I re-ran it at the final tip 1883f12: `at 1883f12211160920510cc7f75a92b398ada030b1 03be150d24c5b055`. The hash is the same, so no test file changed after the table was built; the two later commits touch only `docs/guide.md` and the `run.py` module docstring.

How the checks were run:
- All breaks ran in the scratch `mutate-ENG-226`, created as `checkout.sh scratch "$PROJECT_DIR" mutate-ENG-226 eng-226-bot-drive-end-post eng-226-bot-drive-end-post` at c47d6da. Nothing needed copying: the task tree was clean.
- Provisioning: none beyond stdlib. The discord tests used the stand-in package at `/tmp/implementer-ENG-226/stub2` via `PYTHONPATH`. `PYTHONDONTWRITEBYTECODE=1` was set, so a stale `.pyc` could not mask a same-size break.
- Each break was applied by `/tmp/implementer-ENG-226/mutate.py`, the single test was run (acceptance: `python3 -m unittest discover -s tests/acceptance -p test_drive_end_sweep.py -k <test>`; unit: `python3 -m unittest test_discord.<Class>.<test>` from `bot/tests`), then `git checkout -- <file>` and `git diff --exit-code`.

`tree-record.sh` on the task checkout:
- Before the scratch: status listing empty, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`.
- After `checkout.sh remove`: status listing empty, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`.
- The two match.

Paths: R = `bot/run.py`, T = `bot/discord_transport.py`, F = `bot/fake.py`, A = `tests/acceptance/test_drive_end_sweep.py`, D = `bot/tests/test_discord.py`.

| item | break (file:line, change) | rejected alternative (for a stated choice) | failing assertion |
|------|---------------------------|---------------------------------------------|-------------------|
| A:220 assertion (bot exits as expected) | R:56 DRIVE_END -> `drive-end-missing.py` (import fails) | | A:220 |
| A:238 test | R:566 drop `not quiet and` | | A:247 [first] |
| A:238 claim "recorded" | R:573 record only when not quiet | | A:248 [first] |
| A:238 claim "silently" | R:566 drop `not quiet and` | post old logs too | A:247 [first] |
| A:238 claim "a restart posts nothing" | R:416 `load` returns `{}` | restart without the saved record | A:247 [restart] |
| A:245 row first | R:566 drop `not quiet and` | | A:247 [first] |
| A:245 row restart | R:416 `return {}` | | A:247 [restart] |
| A:247 assertion | R:566 drop `not quiet and` | | A:247 [first] |
| A:248 assertion | R:573 record only when not quiet | | A:248 [first] |
| A:249 assertion | R:449 `"ended": False` | | A:249 [first] |
| A:253 test | R:560 `quiet = seen is None` (start time ignored) | | A:268 [stop] |
| A:253 claim "each end after the start posts" | R:560 `quiet = seen is None` | compare nothing with the start time | A:268 [stop], [interrupted], [drain] |
| A:253 claim "once" | R:455 `or end.end == "interrupted"` | | A:268 [interrupted] |
| A:253 claim "only the ones the owner needs" | R:457 `return turned` | post every end, ignoring `notify` | A:268 [yield with new items] |
| A:266 row stop | R:467 `return "ended"` | | A:270 [stop] |
| A:266 row interrupted | R:455 `or end.end == "interrupted"` | | A:268 [interrupted] |
| A:266 row yield with new items | R:457 `return turned` | | A:268 [yield with new items] |
| A:266 row drain with new items | R:467 else -> `"finished"` | | A:270 [drain with new items] |
| A:266 row running without a pause | R:457 `... or end.end == "running"` | | A:268 [running without a pause] |
| A:268 assertion | R:560 `quiet = seen is None` | | A:268 [stop] |
| A:270 assertion | R:467 `return "ended"` | | A:270 [stop] |
| A:272 test | R:456 drop the `pauses` term | | A:279 |
| A:272 claim "each pause posts once" | R:456 `or end.pauses > 0 and seen["pauses"] == 0` | post only the first pause | A:281 |
| A:272 claim "with its own time" | R:566 insert: set `end.reason` from the log's first `paused until` line | time from an earlier pause line | A:279 |
| A:272 claim "a non-pause running log posts nothing" | R:457 `return turned` | ignore `notify` | A:285 |
| A:279 assertion | R:566 first-pause-line reason (above) | | A:279 |
| A:281 assertion | R:456 `or end.pauses > 0 and seen["pauses"] == 0` | | A:281 |
| A:284 assertion | R:449 `"pauses": end.pauses if end.notify else 0` | | A:284 |
| A:285 assertion | R:457 `return turned` | | A:285 |
| A:287 test | R:454 `... and not seen["interrupted"]` | | A:299 [stop] |
| A:287 claim "posts again" | R:454 `... and not seen["ended"] and not seen["interrupted"]` | the first post stands | A:299 [stop] |
| A:287 claim "only when its end notifies" | R:457 `return (end.notify or end.cls == "yield") and turned` | post a non-notifying end | A:299 [yield] |
| A:297 row stop | R:454 `and not seen["interrupted"]` | | A:299 [stop] |
| A:297 row yield | R:457 `(end.notify or end.cls == "yield")` | | A:299 [yield] |
| A:297 row drain without new items | R:457 `(end.notify or end.cls == "drained")` | | A:299 [drain without new items] |
| A:299 assertion | R:454 `and not seen["interrupted"]` | | A:299 [stop] |
| A:300 assertion | R:469 `return "stopped"` | | A:300 [stop], [yield], [drain] |
| A:302 assertion | R:467 `return "ended"` | | A:302 [stop] |
| A:303 assertion | R:449 `"ended": end.end == "ended" and end.notify` | | A:303 [yield], [drain] |
| A:305 test | R:606 `next(iter(transports.values()))` | | A:310 |
| A:305 claim "one message each" | R:606 first project's transport for all | | A:310 |
| A:305 claim "under their own title" | R:461 regex `Questionz` | | A:312 |
| A:310 assertion | R:606 `next(iter(transports.values()))` | | A:310 |
| A:312 assertion | R:461 regex `Questionz` (heading ignored) | | A:312 |
| A:313 assertion | R:462 fallback `"Questions"` instead of the folder name | | A:313 |
| A:317 test | R:564 add `record.set(path, {"ended": True, ...})` on failure | | A:327 |
| A:317 claim "posts nothing" | R:564 add `await transport.post_message("a drive log could not be read")` | post on a failed read | A:329 |
| A:317 claim "keeps the record" | R:564 mark ended on failure | mark the log seen | A:327 |
| A:317 claim "posts once when it reads" | R:454 `turned = ((False)` | | A:329 |
| A:327 assertion | R:564 mark ended on failure | | A:327 |
| A:329 assertion | R:454 `turned = ((False)` | | A:329 |
| A:330 assertion | R:565 `continue` -> `return` | end the sweep on a failed log | A:330 |
| A:334 row DriveEndError | R:564 log only when not DriveEndError | | A:335 [DriveEndError] |
| A:334 row other | R:564 log only DriveEndError | catch only DriveEndError | A:335 [other] |
| A:335 assertion | R:564 log only when not DriveEndError | | A:335 [DriveEndError] |
| A:336 assertion | R:564 record UNSEEN for a new log on DriveEndError | | A:336 [DriveEndError]; the not-DriveEndError variant fails A:336 [other] |
| A:338 test | R:566 `record.set` moved before the post | | A:343 |
| A:338 claim "keeps the record" | R:566 record before post | update the record before a successful post | A:343 |
| A:338 claim "the next sweep posts once" | R:572 `continue` after the post (no record) | | A:344 |
| A:342 assertion | R:570 `log.exception` -> `pass` | | A:342 |
| A:343 assertion | R:566 record before post | | A:343 |
| A:344 assertion | R:572 `continue` after the post | | A:344 |
| A:346 test | R:445 add `self.entries = {}` after a failed write | | A:351 |
| A:346 claim "posts once" | R:445 `self.entries = {}` | drop the in-memory state when the write fails | A:351 |
| A:346 claim "logs the failure once" | R:430 save unconditionally | | A:352 |
| A:351 assertion | R:445 `self.entries = {}` | | A:351 |
| A:352 assertion | R:430 save unconditionally | | A:352 |
| A:354 test | R:427 `gone = []` | | A:367 |
| A:354 claim "a deleted log loses its entry" | R:427 `gone = []` | | A:367 |
| A:354 claim "an unlistable folder keeps its entries" | R:553 `return` -> `names = []` | treat an unlistable folder as empty | A:367 |
| A:364 assertion | R:552 `log.warning` -> `pass` | | A:364 |
| A:366 assertion | R:573 record only when not quiet | | A:366 |
| A:367 assertion | R:427 `gone = []` | | A:367 |
| A:368 assertion | R:566 `if True:` (post every log) | | A:368 |
| A:370 test | R:609 add `break` after the log | | A:378 |
| A:370 claim "a failing sweep ... still take every request" | R:600 run the sweep before `take_request` in the same `try` | sweep outside its own try | A:380 |
| A:370 claim "a project without a transport" | R:603 skip silently when the project is not in transports | | A:384 |
| A:378 assertion | R:609 `break` after the log | | A:378 |
| A:380 assertion | R:600 sweep before `take_request` in one `try` | | A:380 |
| A:382 assertion | R:609 set a flag, raise after the project loop | | A:382 |
| A:383 assertion | R:609 `log.exception` -> `pass` | | A:383 |
| A:384 assertion | R:603 `if record is None or project not in transports: continue` | | A:384 |
| A:386 test, and claim "summarize runs off the event loop" | R:562 `end = drive_end.summarize(path, board)` | summarize on the event loop thread | A:390 |
| A:390 assertion | R:562 direct call | | A:390 |
| A:392 test, and claim "runs no sweep" | R:603 when record is None, build a record, `{project: None}`, start 0 and sweep | | A:396 |
| A:396 assertion | same | | A:396 |
| A:400 test | R:503 answered before open | | A:415 |
| A:400 claim "new items" | R:502 missing id rendered as `Q9 (gone)` | | A:415 |
| A:400 claim "open first" | R:503 answered before open | | A:415 |
| A:400 claim "then open handoffs" | R:504 handoff list -> `[]` | | A:415 |
| A:400 claim "open handoffs" | R:504-505 drop `and boardlib.is_open(i)` | | A:415 |
| A:400 claim "each once" | R:504 drop `i.id not in new and` | | A:415 |
| A:415 assertion | R:503 answered before open; also R:509 URL for an item without a thread fails here | | A:415 |
| A:423 assertion | R:533 `if True else head` (section always shown) | | A:423 |
| A:425 test, and claim "counted in a closing line" | R:532 `more = []` | | A:436 |
| A:432 assertion | R:525 `budget = TEXT_MAX` | budget ignoring the mention | A:432 |
| A:433 assertion | R:533 header kept only when every item fits | | A:433 |
| A:436 assertion | R:532 `more = []` | | A:436 |
| A:437 assertion | R:532 `len(lines) - n + 1` | | A:437 |
| A:439 test | R:486 `if True: return text` (no cut) | | A:449 |
| A:439 claim "cut to the cap" | R:486 no cut | | A:449 [long reason], [long title] |
| A:439 claim "keeping the mention" | F:71 record `text` without the mention | | A:450 [long reason], [long title] |
| A:444 row long reason | R:486 cut the title to `…` first | title cut before the reason | A:450 [long reason] |
| A:444 row long title | R:495 keep the title's tail: `title[len(title) - keep:]` | | A:450 [long title] |
| A:449 assertion | R:486 no cut | | A:449 |
| A:450 assertion | R:486 title cut first | | A:450 [long reason] |
| A:451 assertion | R:489 `- 11` (over-cut) | | A:451 [long reason] |
| A:452 assertion | R:491 `reason[:keep + 1]` (no `…`) | | A:452 [long reason] |
| A:456 test, and claim "whatever tmpdir is" | R:386 `tempfile.gettempdir()` | record under TMPDIR | A:465 |
| A:456 claim "lives in the per-user state dir" | R:416 `return {}` (record not shared) | | A:466 |
| A:465 assertion | R:386 `gettempdir()` | | A:465 |
| A:466 assertion | R:416 `return {}` | | A:466 |
| A:468 test, and its assertion A:474 | R:52 fallback `/tmp/implementer-ENG-226/xdg` instead of `~/.local/state` | wrong fallback when XDG_STATE_HOME is empty | A:474 |
| A:477 test | R:435 insert `open(self.path, "w").close()` before the temp write | write the record in place | A:494 |
| A:477 claim "is logged" | R:411 warning -> `pass` | | A:488 [not json] |
| A:477 claim "without a crash" | R:410 catch only `OSError` (ValueError escapes) | | A:220 [not json] |
| A:477 claim "an interrupted write keeps the old file" | R:435 truncate first | | A:494 |
| A:483 row not json | R:411 warning -> `pass` | | A:488 [not json] |
| A:483 row wrong shape | R:413 check only `isinstance(entries, dict)` | | A:488 [wrong shape] |
| A:488 assertion | R:411 warning -> `pass` | | A:488 [not json] |
| A:494 assertion | R:435 truncate first | | A:494 |
| D:176 test, and claim "goes to the channel" | T:113 post into a new thread made by `create_thread` | a thread, not the channel | D:180 |
| D:176 claim "pinging only the owner" | T:82 users also hold `Object(id=1)` | | D:182 |
| D:180 assertion | T:113 send `text` without the mention | | D:180 |
| D:182 assertion | T:82 extra user | | D:182 |
| D:183 assertion | T:82 `everyone=True` | | D:183 |
| D:184 assertion | T:82 `roles=True` | | D:184 |
| D:185 assertion | T:118 `{self.channel_id}` instead of the guild id | | D:185 |
| D:627 assertion | R:631 key by board path | | D:627 (failing=None, write_alive, slash) |
| D:629 assertion | R:620 `time.monotonic()` | | D:629 |
| D:630 assertion | R:634 `record={}` | | D:630 |
| D:631 assertion | R:634 `NoticeRecord(<gettempdir>/drive-notices.json)` | | D:631 |
| D:633 test | R:631 later board wins | | D:652 |
| D:633 claim "first board's transport" | R:631 `transports[dirname] = ...` (last wins) | last board wins | D:652 |
| D:633 claim "project dir" (unresolved) | R:631 key `os.path.normpath(dirname)` | resolved key | D:652 |
| D:651 assertion | R:631 call `start_board` once per dir | | D:651 |
| D:652 assertion | R:631 last wins | | D:652 |

## Codegen, build, lint

- `codegen` and `build`: not set in REPO.md.
- `lint` (REPO.md command through run.sh): exit 0. That covers bash -n, py_compile, shellcheck (present, ran), the allow-coverage and load-budget tests, and migration-check.
- `unit`: 160 OK, 63 skipped (discord.py missing; Tooling gaps).
- The acceptance spec ran alone. I did not run the whole acceptance suite, per the instructions. That leaves `test_take_request.py` and `test_drive_end.py` to acceptance-test; they call `request_loop` without the new parameters, which behaves as at the base.
- `git diff --stat origin/main` touches only the files listed above; no tool-made changes to revert.
- No stage was skipped. No process I started is still running.

## Invariant check

- Merging stays gated: upheld. The bot loads `scripts/drive-end.py` by path (`load_drive_end`). The only external call is drive-end's own `lock.sh status`; nothing calls `gh`.
- No owner answer is lost (`bot/**`): upheld. The sweep step runs after `take_request` under its own `try/except Exception` in `request_loop`, so a raising step or a missing transport never stops request taking, the heartbeat, or the next project (A:378-384). Board sync runs in its own `watch` tasks, which the change leaves untouched. summarize runs in a worker thread (A:390), so it cannot stall the Discord event loop that acknowledges interactions.
- Per-user state (LESSONS: two processes agree, never TMPDIR): the record lives at `STATE_DIR/drive-notices.json`; the two-TMPDIR test is A:456.
- No REPO.md field, state-dir format, or template changed, so no migration. The bot creates `drive-notices.json` in the per-user state dir, outside the state dir, as the ticket states.

## Unverified assumptions added

None. The ticket already lists `guild.id` in the thread URL, `channel.send` with `allowed_mentions`, and the `TEXT_MAX` acceptance. The stand-ins for them are `FakeParent.guild`/`send` in `test_discord.py` and `FakeTransport` in the spec.

## Defects fixed in code this ticket adds or changes

None found beyond the work itself.

## Out-of-scope findings

- `bot/tests/test_discord.py` `StartupTest`: `run.STATE_DIR` is computed when `run` is imported, before `setUpModule = isolate` sets `XDG_STATE_HOME`. `run.notices_path()` therefore names the real `~/.local/state/code-factory/drive-notices.json` there, and `start_up`'s `NoticeRecord` reads it (read-only; no write happens because `request_loop` is stubbed). This is a pre-existing pattern: `state_path` has the same import-time binding, and `RequestLoopTest` overrides `run.STATE_DIR` itself. It is harmless today, but a future `start_up` test that lets the record write would touch the owner's real file.

## Verdict
verdict: needs_review
tip: 1883f12211160920510cc7f75a92b398ada030b1
