# ENG-102 implementer report

- Ticket: ENG-102 (bot /drive and /status; slash commands run control.py; request consumer and heartbeat)
- Branch: `eng-102-bot-drive-status-slash-commands`, base `origin/main` 30c6cce
- Tip: `cfed948bf0ea83ab9791bf59dc84f297f3ea0380`
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-102-bot-drive-status-slash-commands` (new checkout; own-commit check skipped: none existed before the call)
- Status: **needs_review**

## Files touched

- `bot/slash.py`: `CONTROL`, `CONTROL_TIMEOUT`, `REPLY_MAX`, `run_control`; `install(client, owner, projects)` registers bug/chore/docs/drive/status, all through one `answer` helper (owner check, resolve, defer, run_control, followup); docstring rewritten.
- `bot/run.py`: `REQUEST_CHECK`, `served_projects`, `write_alive`, `request_source`, `take_request`, `request_loop`, `start_up`; `start_boot_drives` returns the started set; `filed` and `drive_on_answer` deleted (callers use `intake.drive_on_answer`); `on_ready` is log line + reconnect guard + `await start_up(...)`; per-board startup moved into the local `start_board`; docstring updated.
- `bot/intake.py`: docstring only (no longer says the slash commands file through it).
- `bot/tests/test_discord.py`: new `SlashTest` (stub control.py), `StartupTest`, `RequestLoopTest`, `DiscoveryProjectsTest`, and `BootDriveTest.test_returns_the_dirs_it_started`.
- `docs/guide.md`: the phone paragraph and the mermaid `SLASH` node.
- `README.md`: the Discord sentence gains the phone commands (and I reflowed the rest of that paragraph; Quick start block untouched).
- `CHANGELOG.md`: new entry, plus corrections to the earlier ENG-100/ENG-101 entries on this branch that this change made untrue ("nothing reads requests or writes the heartbeat until the bot is updated", "Nothing runs it yet except by hand").

## Tests

`python3 -m unittest discover -s bot/tests` run two ways:
- bot venv (`~/.local/share/code-factory/bot-venv/bin/python`, discord.py 2.4.0): **107 tests, OK**.
- system python3 (no discord.py): 107 tests, OK (37 skipped).

The invariants these tests check:
- SlashTest: exactly five commands, and `drive`/`status` take only `project`. Each command passes the project dir plus the right subcommand and `--source Discord` to CONTROL. `defer(thinking=True)` runs before CONTROL starts (the defer fake records whether the stub has run yet). The reply is one followup. Refusals (non-owner, unknown project, empty with several projects) get only an ephemeral send_message: no defer and no stub run. Reply table: non-zero exit shows stdout, stdout empty shows stderr, neither gives the fallback, timeout gives `control.py timed out` in under 10 s and the stub pid is gone (killed and reaped), and a reply over 2000 is cut to 2000. A filing calls neither `intake.add` nor `run.start_drive` and writes no BACKLOG. The real `control.py` case (with a `TASK-GRAPH.md` from `templates/`) appends `(owner via Discord, ...)` and replies with stdout. A repeat gets a public `Already filed ...` followup and leaves BACKLOG unchanged, and `/status` line 1 is `pay`.
- StartupTest: order is write_alive, slash, board a, board b, boot, discovery, request_loop. `request_loop` gets the very set `start_boot_drives` returned (`assertIs`), and both tasks are kept. Rows where the slash sync raises or `write_alive` raises still run every step in order and log an error.
- RequestLoopTest:
  - A request is removed before `start_drive` (the fake records whether the file still exists) and starts exactly once with `("--from-answer",)` and the reason `drive request via Discord`. This holds with and without `driveOnAnswer`, and later sweeps log no errors.
  - With `booted`, the first sweep covers the request; the next request starts.
  - An unserved request is untouched.
  - A directory, a fifo, or a raising start each log an error while the next project still starts. A raising start's request is gone and not retried.
  - When `write_alive` raises, every request still starts and later sweeps run.
  - Binary, field-less, or empty `source=` content starts with `unknown`.
  - A remove that raises FileNotFoundError starts nothing and logs no error.
  - Duplicate and symlinked boards start once, and a symlink-only board's request is found. `bot.alive` holds the realpath once.
  - `write_alive` replaces a stale file, leaves no temp file, and lists realpaths. The real `control.py drive` on the symlinked project exits 0 (served).
- BootDriveTest: the returned set holds the opted-in project. It leaves out the opted-out one and the one whose start raised. The existing cases keep their assertions.
- DiscoveryProjectsTest (new; none existed): the first opted-in project per state dir, through `intake.drive_on_answer`. DriveHookTest (existing answer test) is unchanged and passes.

No acceptance spec was added or edited, and I did not run the acceptance suite (it is acceptance-test's to run).

## Pre-existing tests edited

- `bot/tests/test_discord.py:SlashTest` was replaced:
  - `setUp` drops `on_filed`.
  - `test_owner_files_each_kind_and_the_drive_hook_runs` became the stub-based command table plus the real-control case.
  - `test_others_and_unknown_projects_are_refused_privately` became the refusal table, with the expected text now `Only the owner can use these commands`, matched via "Only the owner".
- Allowed by the ticket's Tests rule: "Every existing test that pins the old behavior (examples: SlashTest's on_filed hook and its 'files each kind' assertions, ...) gets the new expected value".
- No other existing test changed its assertions.

## Doc claims

- `bot/slash.py` docstring says /bug, /chore, and /docs file a tagged BACKLOG.md item, /drive asks for a drive, /status shows where the project stands, and each one runs scripts/control.py and posts its reply in the channel. Source: `slash.install` (`filing`, `drive`, `status` → `answer` → `run_control`, then `followup.send`).
- `bot/slash.py` comment says refusals come before the defer because only an undeferred response can be ephemeral. Source: `answer`. This is discord.py's ephemeral rule as the design states it.
- `bot/run.py` docstring:
  - Slash commands /bug, /chore, /docs, /drive, and /status run control.py. Source: `slash.install`.
  - The bot starts drive loops at startup for driveOnAnswer projects (`start_boot_drives`), on an answer for such a project (`answered_in`), when a discovery scanner is due (`discovery_loop`), and for each drive request (`request_loop`/`take_request`).
  - Every REQUEST_CHECK seconds it rewrites bot.alive and takes the requests. Source: `request_loop` default `interval=REQUEST_CHECK`.
- `run.start_boot_drives` docstring says it returns the project dirs it started. Source: `started.add` after `start_drive`.
- `run.write_alive` docstring says it replaces bot.alive with each project's resolved dir, one per line. Source: realpath plus `dict.fromkeys`, then `mkstemp` and `os.replace`.
- `run.request_loop` docstring:
  - A request is removed before its drive starts, so it starts at most once, and a failed start drops it. Source: `take_request` runs `os.remove` before `start_drive`.
  - `booted` applies to the first sweep only. Source: `first and project in booted`.
- `run.start_up` docstring gives the order and says the boot drives come before the first sweep. Source: the body's statement order.
- `bot/intake.py`: "scripts/control.py files the items; the bot uses the picker names and the state paths". Sources: `control.py:file_item` calls `intake.add`; `run.py`/`slash.py` use `names`, `resolve`, `drive_request_path`, `alive_path`, and `state_dir`.
- `docs/guide.md` paragraph:
  - A filing leaves a drive request with driveOnAnswer. Source: `control.py:file_item`.
  - `/drive` leaves one whatever driveOnAnswer says, is refused under an interactive manager, and a running loop takes one more pass. Sources: `control.py:drive`, plus drive-loop.sh's `.rerun`, which the design states.
  - The bot picks requests up within seconds. Source: `REQUEST_CHECK = 5`.
  - The `/status` contents. Source: `control.py:status`.
  - Every command runs control.py. Source: `slash.answer`.
- `README.md`: "From your phone, /bug, /chore, and /docs file work, /drive starts a drive, and /status shows where a project stands." Source: same as above.
- `CHANGELOG.md` new entry. Each clause traces to `slash.answer` and `run.request_loop`/`take_request`/`write_alive`. "Every few seconds" is REQUEST_CHECK=5.

## Mutation checks

Each break was applied with a script that replaced exact text, ran the named test in the bot venv, and restored the file. All were undone, and the committed tree passes.

slash.py:
- Drop `--source Discord` from the filing args: the each-command rows bug, chore, and docs fail on the argv assertEqual.
- `/drive` runs `status`: the drive row fails on argv.
- `/status` runs `drive`: the status row fails on argv. In the real-control test, `status.splitlines()[0] == "pay"` fails.
- `defer()` without thinking: the each-command rows fail on the events list.
- Reply via `response.send_message`: the each-command rows fail on events (`public` != `followup`).
- run_control before defer: the rows fail on `("defer", True, True)`.
- Defer before the owner check: every refusal row fails on the event kinds.
- Defer between owner check and resolve: the refusal rows fail on kinds.
- Owner check removed: the non-owner row fails on kinds.
- `run_control` called after a LookupError: the unknown-project and several-projects rows fail on `ran() == []`.
- Refusal text changed: the unknown and several rows fail on `assertIn` text.
- stderr before stdout: the "non-zero exit shows stdout" row fails.
- No stderr fallback: the "stderr when stdout is empty" row fails.
- No final fallback: the "no output at all" row fails.
- `proc.kill()` removed: the timeout row fails on `assertLess(elapsed, 10)` (30.0).
- `await proc.wait()` removed: the timeout row fails with "ProcessLookupError not raised", since the zombie remains.
- Timeout text changed: the timeout row fails.
- No `[:REPLY_MAX]`: the over-2000 row fails.
- `intake.add` called in the handler: the filing test fails on `add.assert_not_called`.
- `run.start_drive` called on a filing: the filing test fails on `start.assert_not_called`.
- Handler writes BACKLOG: the filing test fails on `assertFalse(exists BACKLOG)`.
- Followup text replaced: the filing test fails on `events[-1]`.
- `--source session`: the real-control test fails on the BACKLOG line prefix.
- Reply not stdout (`out[15:]`): the real-control test fails on `first.startswith("Filed for pay: " + line)`.
- Exit 5 replaced with "Already in the backlog.": the real-control test fails on `again.startswith("Already filed ...")`.
- Exit 5 sent ephemeral: the real-control test fails on `again_kind == "followup"`.
- Exit 5 appends to BACKLOG: the real-control test fails on BACKLOG unchanged.
- `status` command not added: the five-commands test fails on the params dict.
- `drive` given `summary`: the five-commands test fails on the params dict.

run.py:
- `started.add` removed: the returns test fails.
- `started.add` placed before the start: the returns test fails, because the raising project is in the set.
- An opted-out project added: the returns test fails.
- `discovery_projects` without the opt-in check: DiscoveryProjectsTest fails.
- `answered_in` with `if True`: DriveHookTest's opt-out test fails.
- `write_alive` without realpath: the write_alive test fails on the first content check. In the symlink test, both rows fail on the alive content.
- `write_alive` without dedupe: the write_alive test fails on the second content check.
- `os.replace` changed to copy: the write_alive test fails on `listdir == ["bot.alive"]`.
- mtime set to 0 after the write: the write_alive test fails on the `control.py drive` returncode (4 != 0).
- `or "unknown"` removed: all three unparseable rows fail.
- `.get("source", "unknown")` with no `or`: the `source=` row fails.
- `errors="replace"` removed: the binary row fails.
- `split("=", 1)` instead of partition: the binary and field-less rows fail.
- `os.remove` dropped: the removal test fails on `assertFalse(lexists(path))`.
- Remove moved after the start: the removal test fails on the starts tuple (`still_there` True).
- Reason without the source: the removal test fails on the starts tuple.
- `lexists` check removed: the removal test fails on `assertNoLogs`.
- An opt-in gate added to take_request: the removal row driveOnAnswer=False fails.
- `covered` ignored: the booted test fails on the first `starts == []`.
- `first and` removed: the booted test fails on the second request's start.
- `first = False` removed: the booted test fails on the second request's start.
- Unserved project swept: the unserved test fails on `starts == []`.
- Unserved request removed without a start: the unserved test fails on `isfile(path)`.
- `isfile` check removed: the fifo row fails on `assertLogs` ERROR. The read blocks until the test's timer opens the write end, then the bad project starts. The directory row cannot tell this break apart, because open raises IsADirectoryError either way; that row's claim (the loop survives) is covered by the next break.
- try around take_request removed: the directory, fifo, and start-raises rows all fail on `after()`'s "began 1 sweeps".
- FileNotFoundError handler removed: the vanish test fails on `assertNoLogs`.
- try around write_alive in the loop removed: the write_alive-failure test fails on `after()`.
- A failed write_alive skips the sweep: the write_alive-failure test fails on the started list.
- `served_projects` resolves realpath: the symlink-only row fails on the started project.
- `os.remove` dropped (symlink test): both rows fail on the started list, with several starts.

start_up:
- write_alive moved after the slash sync: all three rows fail on the order list.
- Slash try removed: the slash row fails on the `self.fail("startup stopped ...")`.
- write_alive try removed: the write_alive row fails on the `self.fail(...)`.
- request_loop started before the boot drives: all rows fail on order.
- Discovery started before boot: all rows fail on order.
- Boards reversed: all rows fail on order.
- `request_loop(boards, set())`: all rows fail on order (the `requests` entry).
- `set(booted)` copy: all rows fail on `assertIs`.
- Discovery task not kept: all rows fail on `len(tasks) == 2`.
- Slash `log.exception` replaced with pass: the slash row fails on `assertLogs`.

Assertions I deleted because no break could fail them on their own:
- The drive-loop.log reason check in the removal test, which only repeated the starts tuple.
- `assertFalse(lexists)` after the first sweep in the booted test. It depended on timing, and its claim is covered by the second-sweep start.

## Codegen, build, lint

- codegen: not set. build: not set.
- lint (`commands.lint` via run.sh): rc 0.
- unit: see above.
- Acceptance: not run (not mine; no spec added).

## Invariant check

- **No owner answer is lost** (`bot/**`): upheld.
  - `answered_in` still starts `--from-answer` only when `intake.drive_on_answer` is true (DriveHookTest unchanged).
  - Boot and discovery keep their logic.
  - Board syncs still start in `on_ready` past the reconnect guard, in board order. A slash sync or `write_alive` failure cannot stop them (tested).
  - The slash handlers' only pre-defer work is the owner check and `intake.resolve` (in-memory), so the defer lands inside the 3 s window.
  - A `control.py` hang is bounded at 30 s and lands after the defer.
- The other invariants (agents, commands, templates, migrations, merging) are untouched by this diff.

## Unverified assumptions added

None. The external behaviors the tests fake (defer followed by `followup.send`, the callback's `project` default, kill on a hung child, the state dir from `XDG_STATE_HOME`) are already listed in the ticket.

## Deviations and notes

- `start_up` also wraps `write_alive` in try/`log.exception`. The ticket names only the slash sync's failure handling, but an unwritable state dir must not stop board syncs, which carry owner answers. A StartupTest row covers it.
- `take_request` raises on a request path that exists but is not a regular file, so the loop's `log.exception` reports it. Opening a fifo would block the event loop and with it every board. A fifo row covers this.
- When both stdout and stderr are empty, the reply is `control.py exited <code> with no output`, because Discord rejects an empty message.
- Locally discord.py is available in `~/.local/share/code-factory/bot-venv`, so the bot tests ran here, not only in CI.

## Out-of-scope findings

- `scripts/control.py` argparse (Python 3.12): a filing summary that is a single word starting with `-` (e.g. `/bug -x`) is parsed as an option, so control.py exits 2 with a usage error, and `--` is rejected as an unrecognized argument in the subparser. I confirmed this with `control.parser().parse_args([..., 'file', 'bug', '--source', 'Discord', '--', '-x'])` → "unrecognized arguments: -- -x". Multi-word summaries with a space are fine. A fix belongs in control.py (ENG-100 territory).
