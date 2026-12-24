# ENG-309 implementer report 5

- Ticket: ENG-309, port drive-loop.sh to drive-loop.py (risk high, milestone M7)
- Branch: `eng-309-port-drive-loop`, based on `origin/main` 998df6f3
- Tip: `4fe5e1c760d17e88c250fb2089bb72d9bee73607`
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-309-port-drive-loop`
- Commits:
  - 299ae173 feat: Port drive-loop.sh to drive-loop.py
  - 923b622e test: Check each port outcome on its own before comparing it with the shell loop's
  - 4fe5e1c7 test: Restart test fails when the loop never starts again (this commit also narrows the `lock_cmd` docstring)

## Files touched

- `scripts/drive-loop.py`: new. The stdlib port of the shell loop. Its module docstring is the .sh header with `.sh` changed to `.py`. Arguments, exit codes, log lines and files are the same as the shell loop's.
- `scripts/drive-loop.sh`: deleted.
- `scripts/control.py`, `scripts/lock.py`, `scripts/next.py`, `scripts/usage-cap.py`, `scripts/agent-cap-guard.py`, `scripts/agent-foreground-guard.py`, `scripts/agent-phase.py`: comments and messages that named `drive-loop.sh` now name `drive-loop.py`.
- `bot/board.py`, `bot/intake.py`, `bot/run.py`: comments now name `drive-loop.py`.
- `commands/drive.md`, `commands/file.md`, `commands/manage.md`, `references/manage/drive.md`, `references/manage/lean.md`, `pipelines/discovery.md`, `templates/PROJECT.md`: prose names `drive-loop.py`.
- `docs/guide.md`: changed three places:
  - the diagram node;
  - the by-hand command, now `python3 scripts/drive-loop.py <state dir>/projects/<slug>`;
  - the Lean bullet.
- `tests/acceptance/drive_loop_stubs.py`: test helpers.
  - Added an in-process launcher for drive-loop.py (time, sleep, replace and link seams).
  - Added `RELEASE_LOCK`, a lock.py stand-in that queues the rerun marker at release.
  - Added `release_queues_rerun`, `archived_bot` and `archived_plugin`.
  - The stub session records `lock_fds`.
- `tests/acceptance/test_drive_loop_port.py`: new. Covers:
  - resolution, mixed runs, and signals;
  - reset-time waits, settings parity, and the renewer;
  - session descriptors, restart, and the log name;
  - running with none of the shell commands the old loop needed.
- `tests/acceptance/test_drive_loop.py`, `tests/acceptance/test_drive_loop_model.py`, `tests/acceptance/models/drive-loop.json`, `tests/acceptance/test_drive_end.py`, `tests/acceptance/test_drive_end_sweep.py`, `tests/acceptance/test_take_request.py`, `tests/acceptance/test_control.py`, `bot/tests/test_discord.py`: changed as listed under "Pre-existing tests edited".
- `$FACTORY_DIR/BACKLOG.md` (state dir, not the repo): added one `(standalone bug) [follow-up ENG-309]` item. It lists the `date -d` reset forms that the port's parser now treats as the one-hour fallback.

## Tests run

| Run | Result |
|---|---|
| `test_drive_loop_port` at the final tip | 10 tests OK |
| `test_drive_loop` | 82 tests OK |
| `test_drive_loop_model` | 149 tests OK (py and sh impls) |
| test_control, test_drive_end, test_drive_end_sweep, test_take_request, test_plugin_callers, test_modelcheck, test_load_budget, test_allow_coverage, test_plugin, test_ci_lint | 204 tests OK |
| Full acceptance suite (`python3 scripts/test-parallel.py`) at 299ae173 | 157/157 modules passed (361 s) |
| `commands.unit` (`bot/tests`) | 163 run, OK, 66 skipped (the `discord` module is not installed and pip is unavailable) |
| `bot/tests/test_discord.py` DriveHookTest, BootDriveTest, RequestLoopTest, with a fake `discord` module on PYTHONPATH | 36 OK |

After 299ae173 only two things changed: test_drive_loop_port.py, and the one-line `lock_cmd` docstring. The port module was rerun at the final tip.

Invariants the tests encode:
- Each loop form holds the project flock against the other.
- A signal during a session leaves both locks free, with the same exit status as the shell loop.
- A usage-limit wait follows the reset text, or falls back to an hour. A time already past rolls over a day.
- Sessions get the same flags and `--settings` value as under the shell loop.
- Renews carry the loop's owner and go through whichever lock.py is present at each call.
- No session inherits the flock or the discovery lock descriptor.
- A restart execs the same file with `--lean` carried over, after both locks are free.
- "No free log name" names drive-loop.py and releases the manager lock.
- A full run invokes none of these commands: `date`, `sleep`, `flock`, `sha1sum`, `hostname`, `awk`, `sed`, `mktemp`, `mv`, `ln`, `gh`.

Launcher-off check (criterion 7): with `DRIVE_LOOP_LAUNCHER=off`, the frozen-clock test fails and `test_at_most_three_usage_limit_waits_in_a_row` times out. With the launcher on, both pass.

No acceptance spec in the `acceptanceHarness` sense was added; every test above is a unittest module run with `python3 -m unittest`.

## Pre-existing tests edited

The rule that allows these edits is ticket criterion 86: the edits are file, stub, and message names, plus the shim-to-launcher setup in Scope items 3 and 4.

- `tests/acceptance/test_drive_loop.py`
  - Removed the date, sleep, mv and ln PATH shims (`FROZEN_DATE`, `SLEEP_SHIM`, `FAST_SLEEP`). Those tests now run through the launcher's `FROZEN_STAMP` and `SLEEPS`. Expected values are unchanged.
  - `test_a_failed_request_write_is_reported` (547), `test_a_failed_request_write_exits_1_naming_the_path` (2032), the plugin-install-incomplete message, and "cannot start again": message text now says `drive-loop.py`.
  - `LITERAL[0]` and `loop_pids` now name drive-loop.py.
  - The restart tests write `LOOP_PY`, or remove drive-loop.py for the "neither" form. The relative-path form uses `scripts/drive-loop.py`.
  - The rerun handoff test and `queue_rerun_at_release` use `RELEASE_LOCK` rather than the python3 shim.
- `tests/acceptance/test_drive_loop_model.py`
  - The `py` impl runs `drive-loop.py` through the launcher; `own_file` handles pass1-self.
  - `copy_plugin` extracts `bot/` at the origin commit for the archived sh impl.
  - `array()` reads Python lists.
  - World env gets `FAST_RENEW=1`.
- `tests/acceptance/models/drive-loop.json`: `origin.commit` is now 998df6f3, which is this branch's base and still holds `scripts/drive-loop.sh`.
- `tests/acceptance/test_control.py`: the assertions at :278, :284, :445 and one more now expect `drive-loop.py`.
- `tests/acceptance/test_drive_end.py`: one comment names drive-loop.py. Added `test_a_log_names_callees_in_either_spelling_with_one_outcome`.
- `tests/acceptance/test_drive_end_sweep.py`, `tests/acceptance/test_take_request.py`: `STUB_DRIVE` is now `drive-loop.py` with a Python body.
- `bot/tests/test_discord.py`: `scripts_dir` writes `drive-loop.py` stubs. The `drive-loop.sh` stub in the resolver-fallback test at :470 is kept on purpose: it tests the `.sh` fallback.

## Doc claims

- The `drive-loop.sh` to `drive-loop.py` renames in the files listed above. Each sentence is true because `scripts/drive-loop.py` exists, `scripts/drive-loop.sh` is gone, and `plugin.script_cmd("drive-loop", ...)` resolves to the `.py`. `ResolveTest` checks the last two.
- `docs/guide.md`: "python3 scripts/drive-loop.py <state dir>/projects/<slug>". Source: `scripts/drive-loop.py:main` and `Loop.__init__`, which read one project-dir argument.
- `scripts/drive-loop.py` module docstring: the .sh header with `.sh` changed to `.py` (port contract).
- `scripts/drive-loop.py:_on_signal` comment: "A SIGINT that reaches the loop while it waits on a child (a session, a lock call, a sleep) is held until the child ends, and dropped unless the child itself died of it". Source: `_Wait` and `_after_child`. SignalTest's SIGINT row checks it.
- `scripts/drive-loop.py:child`: "A signal that ends the loop leaves the child running." `child` never kills the child.
  - Comment there: "A command that cannot start reports where its stderr would have gone, as a shell does." Source: the `OSError` branch.
- `scripts/drive-loop.py:Loop.lock_cmd`: "Runs lock, resolved to whichever form exists at this call." The resolve uses `load_plugin` and `script_cmd` on every call. Narrowed in 4fe5e1c7: it used to add "so a port mid-run never breaks one".
- `scripts/drive-loop.py:Renewer`: "a renew that fails is ignored. After stop() returns no renew runs." Source: the `except Exception: pass`, and the `self.lock` and `stopped` check around each renew.
- `scripts/drive-loop.py` reset-forms comment above `_DATE`. It lists the accepted forms: a month-day (with an optional year after a space or a comma), a 12-hour or 24-hour clock time, or both in either order. It says the other `date -d` forms fall back to an hour. Source: `_DATE`, `_TIME`, `_RESET_FORMS`, `parse_reset`, and `limit_reset`'s `now + 3600`.
- `scripts/drive-loop.py:load_plugin`: "plugin.py of the scripts dir, loaded afresh". It calls `spec_from_file_location` on each call.
- Test helper docstrings in `test_drive_loop_port.py` and `drive_loop_stubs.py` describe what each helper does; I reread each against its code.

## Pinned outputs

None.

## Mutation checks

`mutation-items.py` run the table was built from:

`at 4fe5e1c760d17e88c250fb2089bb72d9bee73607 a838afdb62a543a1`

Where and how the breaks ran:
- Breaks ran in the `mutate-ENG-309` scratch, made with `checkout.py scratch "$PROJECT_DIR" mutate-ENG-309 eng-309-port-drive-loop eng-309-port-drive-loop`. No other provisioning was needed: stdlib only, and the tests copy the scratch's scripts.
- A driver applied each break as an exact one-occurrence text replacement, ran `py_compile`, ran the named tests with `python3 -m unittest` in `tests/acceptance` under `timeout 1500`, then reset with `git checkout -- .` and `git clean`.
- The scratch was first made at 923b622e. The breaks for items up to `test_drive_loop_port.py:359` ran there. Those items have the same lines and text at the final tip, because the only later test edit inserts a line after :360.
- The scratch was then remade at 4fe5e1c7. Every item from `test_drive_loop_port.py:340` on was re-broken there.
- The scratch was removed afterwards with `checkout.py remove`.

`tree-record.py` on the task checkout:
- Before: status listing empty; `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`.
- After: status listing empty; `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`.
- The two match.

Path shorthand in the table: `D` = `scripts/drive-loop.py`, `E` = `scripts/drive-end.py`, `C` = `scripts/control.py`.

| item | break | alternative substituted | failing assertion |
|---|---|---|---|
| tests/acceptance/test_control.py:278 | C:126 loop command `.replace("drive-loop.py", "drive-loop.sh")` | | tests/acceptance/test_control.py:278 |
| tests/acceptance/test_control.py:284 | C:139 text "with drive-loop.py from" changed to "with drive-loop.sh from" | | tests/acceptance/test_control.py:284 |
| tests/acceptance/test_control.py:445 | C:126 loop command `.replace("drive-loop.py", "drive-loop.sh")` | | tests/acceptance/test_control.py:445 |
| tests/acceptance/test_drive_end.py:195 | E:73 `NOT_RUN` accepts `next\.(?:sh)` only | | tests/acceptance/test_drive_end.py:213 |
| claim tests/acceptance/test_drive_end.py:195 "a log names callees in either spelling" | E:73 `NOT_RUN` accepts `.sh` only | | tests/acceptance/test_drive_end.py:213 |
| claim tests/acceptance/test_drive_end.py:195 "with one outcome" | E:72 `STOP` gets `(?!.*\.py)`, so a `.py` stop line gets a different class | | tests/acceptance/test_drive_end.py:213 |
| tests/acceptance/test_drive_end.py:209 | [plugin update] E:70 `plugin-updated:` changed to `plugin-updatedX:`; [wait pick], [drained pick] E:73 `.sh` only; [proxy stop], [forced-pick stop] E:72 `(?!.*\.py)`; [discovery issue] E:74 `PASS` changed to `passX` | | tests/acceptance/test_drive_end.py:212 (plugin update, discovery issue); tests/acceptance/test_drive_end.py:213 (wait, drained, proxy, forced-pick) |
| tests/acceptance/test_drive_end.py:212 | E:70 `plugin-updated:` changed to `plugin-updatedX:` | | tests/acceptance/test_drive_end.py:212 |
| tests/acceptance/test_drive_end.py:213 | E:73 `NOT_RUN` accepts `.sh` only | | tests/acceptance/test_drive_end.py:213 |
| tests/acceptance/test_drive_loop.py:547 | D:704 request-write message prints `"drive-loop.sh"` instead of `NAME` | | tests/acceptance/test_drive_loop.py:547 |
| tests/acceptance/test_drive_loop.py:2032 | D:704 the same | | tests/acceptance/test_drive_loop.py:2032 |
| tests/acceptance/test_drive_loop_port.py:104 | scripts/plugin.py:45 returns `["python3", py]` instead of `sys.executable` | | tests/acceptance/test_drive_loop_port.py:108 |
| claim tests/acceptance/test_drive_loop_port.py:104 "resolves to its py" | scripts/plugin.py:45 returns `"python3"` | | tests/acceptance/test_drive_loop_port.py:108 |
| claim tests/acceptance/test_drive_loop_port.py:104 "no shell script is left" | restore `scripts/drive-loop.sh` from origin/main | | tests/acceptance/test_drive_loop_port.py:109 |
| tests/acceptance/test_drive_loop_port.py:108 | scripts/plugin.py:45 returns `"python3"` | | tests/acceptance/test_drive_loop_port.py:108 |
| tests/acceptance/test_drive_loop_port.py:109 | restore `scripts/drive-loop.sh` from origin/main | | tests/acceptance/test_drive_loop_port.py:109 |
| tests/acceptance/test_drive_loop_port.py:115 | D:804 `fcntl.flock` changed to `fcntl.lockf` | lockf (POSIX record lock) instead of flock | tests/acceptance/test_drive_loop_port.py:128 (py holds rows); tests/acceptance/test_drive_loop_port.py:131 (sh holds rows) |
| claim tests/acceptance/test_drive_loop_port.py:115 "each form" | D:804 `fcntl.lockf`: both directions fail | lockf instead of flock | tests/acceptance/test_drive_loop_port.py:128 (py holds); tests/acceptance/test_drive_loop_port.py:131 (sh holds) |
| claim tests/acceptance/test_drive_loop_port.py:115 "refuses" | D:810 refusal message changed to "loop running for %s" | | tests/acceptance/test_drive_loop_port.py:131 |
| claim tests/acceptance/test_drive_loop_port.py:115 "while the other holds the flock" | D:804 `fcntl.lockf` | lockf instead of flock | tests/acceptance/test_drive_loop_port.py:131 |
| tests/acceptance/test_drive_loop_port.py:122 | [sh holds, ()] D:810 message changed; [sh holds, --from-answer] D:807 `touch(self.rerun)` dropped; [py holds, ()] and [py holds, --from-answer] D:804 flock replaced by `pass` | | tests/acceptance/test_drive_loop_port.py:131; tests/acceptance/test_drive_loop_port.py:132; tests/acceptance/test_drive_loop_port.py:128 |
| tests/acceptance/test_drive_loop_port.py:128 | D:804 flock replaced by `pass` | | tests/acceptance/test_drive_loop_port.py:128 |
| tests/acceptance/test_drive_loop_port.py:131 | D:810 message changed to "loop running for %s" | | tests/acceptance/test_drive_loop_port.py:131 |
| tests/acceptance/test_drive_loop_port.py:132 | D:807 `touch(self.rerun)` dropped | | tests/acceptance/test_drive_loop_port.py:132 |
| tests/acceptance/test_drive_loop_port.py:133 | D:810 the refused loop first runs one stub session (`child([self.claude, "-p", "x"])`) | | tests/acceptance/test_drive_loop_port.py:133 |
| tests/acceptance/test_drive_loop_port.py:135 | D:1261 before closing, `end()` starts `/bin/sleep 8` with `pass_fds=(flock_fd,)` | | tests/acceptance/test_drive_loop_port.py:135 |
| tests/acceptance/test_drive_loop_port.py:146 | D:804 flock replaced by `pass` | | tests/acceptance/test_drive_loop_port.py:146 |
| tests/acceptance/test_drive_loop_port.py:147 | D:832 lock `release` right after acquire | | tests/acceptance/test_drive_loop_port.py:147 |
| tests/acceptance/test_drive_loop_port.py:152 | D:834 the handler loop installs SIGTERM only | | tests/acceptance/test_drive_loop_port.py:157 |
| claim tests/acceptance/test_drive_loop_port.py:152 "each signal" | [SIGTERM] D:834 SIGHUP only; [SIGHUP] D:834 SIGTERM only; [SIGINT] D:191 `if False:` makes SIGINT fatal at once | SIGINT fatal at once instead of bash's deferral | tests/acceptance/test_drive_loop_port.py:157 (TERM, HUP); tests/acceptance/test_drive_loop_port.py:158 (INT) |
| claim tests/acceptance/test_drive_loop_port.py:152 "during a session" | D:832 release right after acquire, so no lock is held during the session | | tests/acceptance/test_drive_loop_port.py:147 |
| tests/acceptance/test_drive_loop_port.py:154 | [SIGTERM] D:834 SIGHUP only; [SIGHUP] D:834 SIGTERM only; [SIGINT] D:191 `if False:` | | tests/acceptance/test_drive_loop_port.py:157; tests/acceptance/test_drive_loop_port.py:157; tests/acceptance/test_drive_loop_port.py:158 |
| tests/acceptance/test_drive_loop_port.py:157 | D:834 SIGTERM only (a HUP leaves the manager lock held) | | tests/acceptance/test_drive_loop_port.py:157 |
| tests/acceptance/test_drive_loop_port.py:158 | D:191 `if False:`: SIGINT fatal at once, rc -2 against the shell's 0, locks free | | tests/acceptance/test_drive_loop_port.py:158 |
| tests/acceptance/test_drive_loop_port.py:206 | D:1122 `return "redo"` replaced by `raise Stop(3)` | | tests/acceptance/test_drive_loop_port.py:206 |
| tests/acceptance/test_drive_loop_port.py:207 | D:1122 `return "redo"` changed to `return "continue"` (the limit pass counts toward the cap) | | tests/acceptance/test_drive_loop_port.py:207 |
| tests/acceptance/test_drive_loop_port.py:210 | D:1118 note changed to "hit the limit; paused until" | | tests/acceptance/test_drive_loop_port.py:210 |
| tests/acceptance/test_drive_loop_port.py:215 | D:488 `parse_reset` returns None | | tests/acceptance/test_drive_loop_port.py:223 |
| claim tests/acceptance/test_drive_loop_port.py:215 "reset text waits" | D:488 `parse_reset` returns None | | tests/acceptance/test_drive_loop_port.py:223 |
| tests/acceptance/test_drive_loop_port.py:217 | [12-hour time] D:513 meridian `startswith("a")`; [time with minutes] D:509 minute set to 0; [month-day without a comma] D:502 day+1; [month-day with a comma] D:483 first form accepts `,?`; [parenthesized zone] D:529 regex keeps `(`; [unparseable text] D:495 no-match returns now+600; [past today] D:535-536 rollover dropped | comma form accepted (row 4) | tests/acceptance/test_drive_loop_port.py:228; tests/acceptance/test_drive_loop_port.py:228; tests/acceptance/test_drive_loop_port.py:228; tests/acceptance/test_drive_loop_port.py:225; tests/acceptance/test_drive_loop_port.py:223; tests/acceptance/test_drive_loop_port.py:225; tests/acceptance/test_drive_loop_port.py:227 |
| tests/acceptance/test_drive_loop_port.py:223 | D:488 `parse_reset` returns None | | tests/acceptance/test_drive_loop_port.py:223 |
| tests/acceptance/test_drive_loop_port.py:225 | D:534 fallback `now + 7200` | | tests/acceptance/test_drive_loop_port.py:225 |
| tests/acceptance/test_drive_loop_port.py:227 | D:535-536 `t += 86400` rollover dropped | | tests/acceptance/test_drive_loop_port.py:227 |
| tests/acceptance/test_drive_loop_port.py:228 | D:509 minute set to 0 | | tests/acceptance/test_drive_loop_port.py:228 |
| tests/acceptance/test_drive_loop_port.py:239 | D:1245 `raise Stop(self.status or 3)` | | tests/acceptance/test_drive_loop_port.py:239 |
| tests/acceptance/test_drive_loop_port.py:247 | D:901 `*self.mcp_args` dropped from claude argv | | tests/acceptance/test_drive_loop_port.py:258 |
| claim tests/acceptance/test_drive_loop_port.py:247 "both forms pass the same session flags" | D:901 `*self.mcp_args` dropped | | tests/acceptance/test_drive_loop_port.py:258 |
| tests/acceptance/test_drive_loop_port.py:253 | [installed with a foreign plugin] D:849 foreign plugins mapped to True; [plugin dir, no other plugin] D:854 `--plugin-dir` dropped | | tests/acceptance/test_drive_loop_port.py:258; tests/acceptance/test_drive_loop_port.py:258 |
| tests/acceptance/test_drive_loop_port.py:256 | D:162 `guards` order reversed | | tests/acceptance/test_drive_loop_port.py:256 |
| tests/acceptance/test_drive_loop_port.py:258 | D:901 `*self.mcp_args` dropped | | tests/acceptance/test_drive_loop_port.py:258 |
| tests/acceptance/test_drive_loop_port.py:283 | D:566 renewer returns after its first renew | | tests/acceptance/test_drive_loop_port.py:297 |
| claim tests/acceptance/test_drive_loop_port.py:283 "renews" | D:566 one renew, then the thread returns | | tests/acceptance/test_drive_loop_port.py:297 |
| claim tests/acceptance/test_drive_loop_port.py:283 "reach a lock replaced mid run" | D:556 and D:566: the Renewer copies lock.py at start and renews through that pinned copy | lock pinned at start instead of resolved per call | tests/acceptance/test_drive_loop_port.py:297 |
| tests/acceptance/test_drive_loop_port.py:291 | D:1245 `raise Stop(self.status or 3)` | | tests/acceptance/test_drive_loop_port.py:291 |
| tests/acceptance/test_drive_loop_port.py:293 | D:814 owner prefix `loop-` | | tests/acceptance/test_drive_loop_port.py:293 |
| tests/acceptance/test_drive_loop_port.py:297 | D:566 return after the first renew | | tests/acceptance/test_drive_loop_port.py:297 |
| tests/acceptance/test_drive_loop_port.py:298 | D:566 renew with owner `"x"` | | tests/acceptance/test_drive_loop_port.py:298 |
| tests/acceptance/test_drive_loop_port.py:300 | D:165 `RENEW_EVERY = 19` | | tests/acceptance/test_drive_loop_port.py:300 |
| tests/acceptance/test_drive_loop_port.py:301 | D:1261 `end()` forks a child that closes stdio and lingers 8 s | | tests/acceptance/test_drive_loop_port.py:301 |
| tests/acceptance/test_drive_loop_port.py:302 | D:1261 `/bin/sleep 8` started with `pass_fds=(flock_fd,)` | | tests/acceptance/test_drive_loop_port.py:302 |
| tests/acceptance/test_drive_loop_port.py:303 | D:1252 the release in `end()` replaced by `release_rc = 0` | | tests/acceptance/test_drive_loop_port.py:303 |
| tests/acceptance/test_drive_loop_port.py:309 | D:804 and D:227: flock fd set inheritable, Popen `close_fds=False` | children inherit the descriptor | tests/acceptance/test_drive_loop_port.py:315 |
| claim tests/acceptance/test_drive_loop_port.py:309 "sessions hold no lock descriptor" | D:991 and D:227: discovery fd inheritable, `close_fds=False` | | tests/acceptance/test_drive_loop_port.py:315 |
| tests/acceptance/test_drive_loop_port.py:312 | D:1245 `raise Stop(self.status or 3)` | | tests/acceptance/test_drive_loop_port.py:312 |
| tests/acceptance/test_drive_loop_port.py:314 | D:1236 `if self.passes:` changed to `if False:` (no pass after discovery) | | tests/acceptance/test_drive_loop_port.py:314 |
| tests/acceptance/test_drive_loop_port.py:315 | D:804 and D:227: flock fd inheritable, `close_fds=False` | | tests/acceptance/test_drive_loop_port.py:315 |
| tests/acceptance/test_drive_loop_port.py:316 | D:1252 `release_rc = 0` (no release) | | tests/acceptance/test_drive_loop_port.py:316 |
| tests/acceptance/test_drive_loop_port.py:340 | D:1252 and D:1266: the rerun check and `execvp` moved before the manager-lock release; the after-release branch removed | exec before release | tests/acceptance/test_drive_loop_port.py:361 |
| claim tests/acceptance/test_drive_loop_port.py:340 "restart" | D:1252 and D:1266: exec before release | exec before release | tests/acceptance/test_drive_loop_port.py:361 |
| tests/acceptance/test_drive_loop_port.py:343 | [(), queued] D:1274 `if not restart:` changed to `if True:`; [--lean, queued] D:1270 `--lean` dropped; [(), not queued] D:1266 `elif True:` | | tests/acceptance/test_drive_loop_port.py:356; tests/acceptance/test_drive_loop_port.py:363; tests/acceptance/test_drive_loop_port.py:359 |
| tests/acceptance/test_drive_loop_port.py:356 | D:1274 `if True:`: "cannot start again", rc 1 | | tests/acceptance/test_drive_loop_port.py:356 |
| tests/acceptance/test_drive_loop_port.py:357 | D:1280 one stub session runs before the exec | | tests/acceptance/test_drive_loop_port.py:357 |
| tests/acceptance/test_drive_loop_port.py:359 | D:1266 `elif True:` (restart without a marker) | | tests/acceptance/test_drive_loop_port.py:359 |
| tests/acceptance/test_drive_loop_port.py:361 | D:1252 and D:1266: exec before release | exec before release | tests/acceptance/test_drive_loop_port.py:361 |
| tests/acceptance/test_drive_loop_port.py:363 | D:1270 `--lean` dropped from the restart argv | | tests/acceptance/test_drive_loop_port.py:363 |
| tests/acceptance/test_drive_loop_port.py:368 | D:655 `suffix > 999` (the loop runs on with a `_100` log) | | tests/acceptance/test_drive_loop_port.py:376 |
| claim tests/acceptance/test_drive_loop_port.py:368 "no free log name" | D:655 `suffix > 999` | | tests/acceptance/test_drive_loop_port.py:376 |
| claim tests/acceptance/test_drive_loop_port.py:368 "names the loop" | D:656 message prints `"drive-loop"` instead of `NAME` | | tests/acceptance/test_drive_loop_port.py:378 |
| tests/acceptance/test_drive_loop_port.py:376 | D:655 `suffix > 999` | | tests/acceptance/test_drive_loop_port.py:376 |
| tests/acceptance/test_drive_loop_port.py:377 | D:658 `raise Stop(2)` | | tests/acceptance/test_drive_loop_port.py:377 |
| tests/acceptance/test_drive_loop_port.py:378 | D:656 `"drive-loop"` instead of `NAME` | | tests/acceptance/test_drive_loop_port.py:378 |
| tests/acceptance/test_drive_loop_port.py:380 | D:719 `release_on_exit` skips the release | | tests/acceptance/test_drive_loop_port.py:380 |
| tests/acceptance/test_drive_loop_port.py:394 | D:253 `hm()` first runs `subprocess.run(["date"])` | | tests/acceptance/test_drive_loop_port.py:419 |
| claim tests/acceptance/test_drive_loop_port.py:394 "a full run" | D:1122 limit pass `return "continue"` (pass numbering shifts) | | tests/acceptance/test_drive_loop_port.py:425 |
| claim tests/acceptance/test_drive_loop_port.py:394 "without them" | D:253 `hm()` runs `date` | | tests/acceptance/test_drive_loop_port.py:419 |
| tests/acceptance/test_drive_loop_port.py:419 | D:253 `hm()` runs `date` | | tests/acceptance/test_drive_loop_port.py:419 |
| tests/acceptance/test_drive_loop_port.py:420 | D:1245 `raise Stop(self.status or 3)` | | tests/acceptance/test_drive_loop_port.py:420 |
| tests/acceptance/test_drive_loop_port.py:423 | D:1118 note changed to "hit the limit; paused until" | | tests/acceptance/test_drive_loop_port.py:423 |
| tests/acceptance/test_drive_loop_port.py:425 | D:1122 limit pass `return "continue"` | | tests/acceptance/test_drive_loop_port.py:425 |
| tests/acceptance/test_drive_loop_port.py:427 | D:1241 one more note after "ended" | | tests/acceptance/test_drive_loop_port.py:427 |
| tests/acceptance/test_drive_loop_port.py:428 | D:1099 a "stopped: x" note on pass 3 (the class becomes stop) | | tests/acceptance/test_drive_loop_port.py:428 |

### Test edits made while building the table

- In SignalTest and SettingsParityTest, the port-only checks (now :157 and :256) were moved ahead of the sh comparison. Before the move, no break of drive-loop.py could fail them, because the comparison failed first.
- In LogNameTest, `calls(s) == []` (:376) moved to the front, for the same reason.
- RestartTest gained `self.assertTrue(os.path.exists(restarts), "the loop started again")` (:361). The first exec-before-release break passed the test. The marker is queued only at the release, so an exec moved before the release never fired, and the test then failed on a FileNotFoundError rather than on an assertion.

### Ticket-named model mutations (criterion 73)

Each break was applied to `scripts/drive-loop.py` and the whole `test_drive_loop_model` module was run. The failing assertions sit in `modelcheck.py`'s transition checks, not in a test-file line.

| Break | Result | Model tests that failed |
|---|---|---|
| Skip the plugin-updated end: D:1026 `if not missing:` changed to `if True:` | 8 failures | `test_py_updated_pass1_next` ("is_updated is false after the input"), `test_py_updated_between_lock`, `test_py_updated_pass1_self`, and others |
| Drop the request after a yield: D:1263-1265 `leave_request` replaced by `pass` | 16 failures | `test_py_lean_yield_waiting_full` ("is_yielded is false"), `test_py_updated_between_guard`, and others |
| Keep the manager lock after an end: D:1252 `release_rc = 0` | 31 failures | `test_py_restart_answer`, `test_py_start_discovery_due`, `test_py_lean_yield_yield_waiting`, and others |
| Let a second consecutive failed pass retry: D:1132 `self.failed >= 3` | 2 failures | `test_py_start_fail_twice` and `test_py_start_driver_fails` ("0 != 1 : exit code") |

The exec-before-release mutation (criterion 84) is the `:340` and `:361` rows above.

## Codegen, build, lint

- `codegen` and `build` are not set.
- `commands.lint` passed at 299ae173: py_compile, test_allow_coverage 20 OK, test_load_budget 8 OK, migration-check.
- Since then only test_drive_loop_port.py and a docstring changed. Both pass `py_compile`.
- `git diff --stat origin/main` shows only the files listed above; there are no tool artifacts.
- I could not run `bot/tests/test_discord.py` in full: there is no `discord` module and pip is unavailable. The drive-related classes passed with a fake module.

## Invariant check

- The project flock still excludes a second loop, in either form (MixedRunTest).
- The manager lock is released on every exit path that held it: the normal end, the signal path, Stop, and a traceback, via `release_on_exit` in `main`'s finally.
- Drive request and rerun file names are unchanged, so the bot finds them (bot intake tests, test_take_request).
- No session, driver, or lock call holds the flock or the discovery lock (SessionDescriptorTest; flock descriptors are non-inheritable).
- The restart happens only after both locks are released.

## Behavior differences from the shell loop

None of these is fixed in this branch.

- `date -d` reset forms that the port does not parse fall back to an hour: weekdays, `tomorrow`, zone names, numeric dates, and a bare 4-digit time. These are filed in BACKLOG.md.
- Stopping the renewer waits for an in-flight renew; the shell's kill did not.
- A non-integer `CODE_FACTORY_DRIVE_MAX` or `CODE_FACTORY_DRIVE_LIMIT_WAIT` gives a traceback and exit 1. Bash arithmetic had quirks of its own here.
- The restart uses `os.execvp`, so the `bash` of a `.sh` fallback is found on PATH.

## Unverified assumptions added to the ticket

None.

## Defects fixed in code this ticket adds

- `scripts/drive-loop.py:Loop.lock_cmd`: when plugin.py itself was missing, the loop printed "no script named lock". It now prints `cannot load .../plugin.py` with rc 2. Covered by the model's between-plugin-py and pass1-plugin-py states.
- `_Wait` and `_after_child` now act only on the main thread, so a renew never takes a deferred SIGINT. Covered by SignalTest's SIGINT row.

## Out-of-scope findings

None.

## Verdict

verdict: needs_review
tip: 4fe5e1c760d17e88c250fb2089bb72d9bee73607
