# ENG-305 implementer report 9

- Ticket: ENG-305, port question-bot.sh to question-bot.py, with its model and the systemd unit rewrite (Re-spec 2 pass)
- Branch: `eng-305-port-question-bot`
- Tip: `9b389c83ace1a3f70a46b667a89561cf89ad832f`
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-305-port-question-bot`
- Base: `origin/main`; merge-base and the model's `origin.commit` stay `c4a1099`. `origin/main` has moved to `0e8336a` (four ports). This pass is a re-spec, not a `(rebase)` rework, so I did not merge main. Tech-lead's rebase (or a `(rebase)` rework) brings it in.
- `checkout.sh task` reused the checkout at `fe0d2a9`. No `origin/eng-305-port-question-bot` ref existed, so the own-commit check was skipped (common.md Skips), and the tip was unchanged anyway.

Commits on top of `fe0d2a9`:
- `afb2a48`: the in-unit rewrite, the resolved-path match, the kept PATH, the restore after a failed reload, the wrapper's 127/126 loop, the model's bare start and lost-lock records, and the new tests.
- `9b389c8`: the new tests moved after the existing ones, so existing test lines keep their numbers and their earlier mutation rows stay valid.

## Files touched

- `scripts/question-bot.py`:
  - `WRAPPER`: a launch `FileNotFoundError` is rc 127 and any other `OSError` is rc 126. Either way the wrapper logs, sleeps, and loops.
  - `write_unit(path)`: takes the PATH value as an argument.
  - New `names_this_plugins_sh`: true for an absolute token with basename `question-bot.sh` whose directory realpaths to this plugin's `scripts/`.
  - `stale_unit`: returns the unit's bytes, or None.
  - `rewrite_stale_unit`: no longer skips inside the unit. It keeps the stale unit's `Environment="PATH=..."` value, falling back to the current PATH. When `daemon-reload` fails, it writes the old bytes back and exits 1 with a stderr line.
  - `install_service`: passes the current PATH.
- `tests/acceptance/botfakes.py`: the systemctl stub's `daemon-reload` exits `${STUB_RELOAD_FAIL:-0}`.
- `tests/acceptance/models/question-bot.json`:
  - New input `start-bare`.
  - Transitions `idle-start-bare`, `running-start-bare`, `running-only-start-bare`, `no-settings-start-bare`, and `no-boards-start-bare` (exit 1, the no-boards line on stderr, stdout `[]`).
  - Five `impossible` entries for the unit states.
  - The model now has 107 transitions.
- `tests/acceptance/test_question_bot_model.py`:
  - `input_start_bare`.
  - `records_name_the_holder`: `bot.pid` names a live process, and `bot.signature` is the signature of the boards on that process's command line.
  - `is_running` now requires `records_name_the_holder`.
- `tests/acceptance/test_question_bot_unit.py`:
  - Module docstring updated.
  - The PATH assertion expects the stale unit's value.
  - The in-unit test is flipped to `test_a_start_inside_the_unit_with_no_bot_rewrites`.
  - New class `RewriteDetails`: in-unit with a mismatched bot, symlinked plugin root, PATH fallback, failed reload.
- `tests/acceptance/test_question_bot_wrapper.py`:
  - The killed-wrapper test raises when the wrapper outlives SIGKILL (`require_gone`).
  - New classes `OrphanedBot` (no second bot) and `LaunchErrors` (127/126 loop).
- Ticket file: one Unverified assumption added (below).

## Tests run

From the task checkout, `bash scripts/test-parallel.sh -j 8 <modules>`, each module alone:
- At `afb2a48`: `test_question_bot_model` (214 cases = 107 transitions x `sh`, `py`), `_stale`, `_service`, `_service_edges`, `_only`, `_pid`, `test_modelcheck`, `test_allow_coverage`, `test_control`, `test_plugin_callers`, `test_load_budget`. Result: 11/11 modules passed.
- At the tip content: `test_question_bot_unit` 12 OK and `test_question_bot_wrapper` 17 OK. `question-bot.py` and the model files are unchanged between the two commits.

`commands.unit`: 163 run, OK, 66 skipped (discord.py absent locally, as REPO.md Tooling gaps says). The whole `commands.acceptance` suite was not run.

Acceptance spec files edited in this pass: `test_question_bot_unit.py`, `test_question_bot_wrapper.py`, `test_question_bot_model.py`, `botfakes.py` (helper). Each was run alone as above. The single-file form is `python3 -m unittest discover -s tests/acceptance -p <file>`; `commands.acceptanceSetup` is empty. No case skipped.

Invariants the new tests encode:
- A start inside the unit rewrites a stale unit and reloads. It does not restart, keeps the mismatch exit 1 and its message, and leaves the running bot and `bot.pid` alone.
- The match is by resolved directory, not text. A symlinked root is rewritten; the foreign-path row stays untouched (existing test).
- The rewrite keeps the stale unit's PATH, or uses the current PATH when the unit has none.
- A failed `daemon-reload` leaves the stale bytes in place, starts and restarts nothing, and the next start retries.
- A bot orphaned by a killed wrapper keeps the lock, so a start adds no second bot.
- A bot that cannot be launched is logged with 127 (missing) or 126 (not executable). The wrapper lives on and holds the lock.
- Model: a bare `start` on an empty registry exits 1 with the line on stderr and nothing on stdout. After a lost lock, `bot.pid` and `bot.signature` describe the winner.

## Pre-existing tests edited

All are branch tests from the earlier pass. None is on base.
- `test_question_bot_unit.py:StaleUnitRows.test_a_stale_unit_is_rewritten_and_reloaded_before_the_restart_once:79`: now expects `Environment="PATH=/usr/bin:/bin"`, the stale unit's value, instead of the invoking PATH. This is Scope's "a test on the branch that asserts ... the rewrite carries the current `PATH` ... gets the new expected value".
- `test_question_bot_unit.py:RewriteOnEveryStartPath.test_a_start_inside_the_unit_does_not_rewrite` became `test_a_start_inside_the_unit_with_no_bot_rewrites`, asserting the unit changed. Same Scope rule (in-unit untouched). The module docstring no longer says the rewrite happens only on a start that would start the bot.
- `test_question_bot_wrapper.py:LockSurvivesExec.test_a_bot_whose_wrapper_was_killed_keeps_the_lock:112`: the unchecked `wait_for` became `require_gone(wrapper)`, which raises when the wrapper survives. This follows criterion 9's "asserts the wrapper is gone before it checks `status`".

## Doc claims

- `scripts/question-bot.py`, the `WRAPPER` comment: "A bot that cannot be launched counts as a bot exit with the shell's code for it (127 missing, 126 not executable), and the loop goes on holding the lock." Source: the `try/except` in `WRAPPER`, checked by `LaunchErrors`.
- `names_this_plugins_sh` docstring: "True when `token` is an absolute question-bot.sh path in the directory this plugin's scripts/ resolves to, however either path is spelled." Source: `isabs`, `basename`, and the `realpath` equality.
- `stale_unit` docstring: "The installed unit's bytes when its ExecStart runs this plugin's question-bot.sh and that file is gone; else None." Source: the last `ExecStart=` line, any token matching, and `not os.path.exists(STALE_SCRIPT)`.
- Comment in `rewrite_stale_unit`: "Keep the PATH the owner's installing shell recorded: this start may run in a session or a drive loop." Source: the `re.findall` of `Environment="PATH=(.*)"` (last match).
- Comment in `rewrite_stale_unit`: "systemd keeps the old ExecStart; a rewritten file left in place would read as current to later starts." Source: `stale_unit` returns None for a `.py` ExecStart, so no later start would reload.
- New stderr line: "systemctl --user daemon-reload failed after rewriting <unit>; the unit was put back as it was". Source: the restore just above it.
- `test_question_bot_unit.py` module docstring: "rewrites ... on every start path, inside the unit too, keeping its PATH and undoing a failed reload". Source: `start()` calls `rewrite_stale_unit()` after the three exits, with no `in_unit` test.
- `test_question_bot_model.py:records_name_the_holder` docstring. Source: the cmdline parse (boards after the plugin root argument, as both wrappers pass them) and the signature over root, empty tree id, and boards.
- `botfakes.py`: no docstring changed.

## Pinned outputs

None.

## Mutation checks

Built from `mutation-items.sh <task checkout> origin/main` at the tip:
`at 9b389c83ace1a3f70a46b667a89561cf89ad832f 9af0f291164b3fb7`

The rows below cover every item whose line or text changed in this pass. Items whose line and text are unchanged since `ENG-305-implementer-5.md` keep their rows there. I kept the new tests after the existing ones so those lines did not move.

The checks ran in the `mutate-ENG-305` scratch:
- Created with `checkout.sh scratch "$PROJECT_DIR" mutate-ENG-305 eng-305-port-question-bot eng-305-port-question-bot` at `9b389c8`. The task checkout had no uncommitted change, so nothing was copied in.
- Provisioning: none needed (stdlib only, no lockfile, no codegen, `commands.acceptanceSetup` empty).
- Each break was one Edit in the scratch, then one test run alone (`python3 -m unittest <module>.<Class>.<test>`, cwd `<scratch>/tests/acceptance`). I read the first failure's frames in the test file.
- After each break: `git checkout -- <file>`, then `git diff --exit-code`, which was clean every time.

`tree-record.sh` of the task checkout before the scratch was created and after it was removed: no status lines, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times. They match.

Stated choices, broken with the rejected alternative:
- Token compared with the plugin path as text (row `u:229` symlink): only the symlink test fails; `StaleUnitRows` (the foreign-path row included) passes under it.
- Rewrite writes the invoking PATH (row `u:79`).
- Rewritten file left in place after a failed reload (row `u:250`).
- Wrapper exits on a launch error (claim row `w:349` "cannot be launched").
- No rewrite inside the unit (rows `u:150`, `u:222`).

Legend: `u:` is `tests/acceptance/test_question_bot_unit.py`, `w:` is `tests/acceptance/test_question_bot_wrapper.py`, and `qb:` is `scripts/question-bot.py`.

| item | break (file:line, change) | failing assertion |
|---|---|---|
| tests/acceptance/test_question_bot_unit.py:79 | qb:392 `write_unit(paths[-1] if paths else os.environ.get("PATH", ""))` -> `write_unit(os.environ.get("PATH", ""))` (rejected alternative: the invoking PATH) | tests/acceptance/test_question_bot_unit.py:79 |
| tests/acceptance/test_question_bot_unit.py:146 | qb:382 insert `if in_unit(): return` before `old = stale_unit()` | tests/acceptance/test_question_bot_unit.py:150 |
| claim tests/acceptance/test_question_bot_unit.py:146 a start inside the unit | qb:382 insert `if in_unit(): return` | tests/acceptance/test_question_bot_unit.py:150 |
| claim tests/acceptance/test_question_bot_unit.py:146 with no bot | qb:382 insert `if in_unit() and not running(): return` | tests/acceptance/test_question_bot_unit.py:150 |
| claim tests/acceptance/test_question_bot_unit.py:146 rewrites | qb:392 `write_unit(paths[-1] if paths else ...)` -> `(paths[-1] if paths else ...)` (no write) | tests/acceptance/test_question_bot_unit.py:150 |
| tests/acceptance/test_question_bot_unit.py:150 | qb:382 insert `if in_unit(): return` | tests/acceptance/test_question_bot_unit.py:150 |
| tests/acceptance/test_question_bot_unit.py:210 | qb:393 `if call("systemctl", "--user", "daemon-reload")[0]:` -> `if not call(...)[0]:` (a working reload takes the failure exit) | tests/acceptance/test_question_bot_unit.py:210 (called from line 233) |
| tests/acceptance/test_question_bot_unit.py:211 | qb:363 realpath equality -> `token == STALE_SCRIPT` | tests/acceptance/test_question_bot_unit.py:211 (called from line 233) |
| tests/acceptance/test_question_bot_unit.py:213 | qb:458 `if in_unit() and os.path.isfile(UNIT_FILE) and running():` -> `if False and ...` | tests/acceptance/test_question_bot_unit.py:219 |
| claim tests/acceptance/test_question_bot_unit.py:213 a start inside the unit | qb:458 `in_unit()` -> `False` | tests/acceptance/test_question_bot_unit.py:219 |
| claim tests/acceptance/test_question_bot_unit.py:213 with a mismatched bot | qb:458 condition + `and read(SIGFILE) == sig` (exit only on a matching bot) | tests/acceptance/test_question_bot_unit.py:219 |
| claim tests/acceptance/test_question_bot_unit.py:213 rewrites | qb:382 insert `if in_unit(): return` | tests/acceptance/test_question_bot_unit.py:222 |
| claim tests/acceptance/test_question_bot_unit.py:213 and exits 1 | qb:461 `sys.exit(1)` -> `sys.exit(0)` | tests/acceptance/test_question_bot_unit.py:219 |
| claim tests/acceptance/test_question_bot_unit.py:213 without a restart | qb:461 insert `call("systemctl", "--user", "restart", UNIT)` before `sys.exit(1)` | tests/acceptance/test_question_bot_unit.py:225 |
| tests/acceptance/test_question_bot_unit.py:214 | qb:479 `print(f"started (pid` -> `print(f"begun (pid` | tests/acceptance/test_question_bot_unit.py:214 |
| tests/acceptance/test_question_bot_unit.py:219 | qb:461 `sys.exit(1)` -> `sys.exit(0)` | tests/acceptance/test_question_bot_unit.py:219 |
| tests/acceptance/test_question_bot_unit.py:220 | qb:460 `to replace the bot run: systemctl --user restart {UNIT}` -> `to replace the bot, restart it from a normal shell` | tests/acceptance/test_question_bot_unit.py:220 |
| tests/acceptance/test_question_bot_unit.py:222 | qb:382 insert `if in_unit(): return` | tests/acceptance/test_question_bot_unit.py:222 |
| tests/acceptance/test_question_bot_unit.py:223 | qb:348 `question-bot.py run` -> `question-bot.py run-bot` | tests/acceptance/test_question_bot_unit.py:223 |
| tests/acceptance/test_question_bot_unit.py:224 | qb:393 `if call(... "daemon-reload")[0]:` -> `if False:` (no reload) | tests/acceptance/test_question_bot_unit.py:224 |
| tests/acceptance/test_question_bot_unit.py:225 | qb:461 insert `call("systemctl", "--user", "restart", UNIT)` before `sys.exit(1)` | tests/acceptance/test_question_bot_unit.py:225 |
| tests/acceptance/test_question_bot_unit.py:226 | qb:461 insert a write of `none` to `PIDFILE` before `sys.exit(1)` | tests/acceptance/test_question_bot_unit.py:226 |
| tests/acceptance/test_question_bot_unit.py:227 | qb:461 insert `kept = read(PIDFILE); stop(); <write kept back to PIDFILE>` before `sys.exit(1)` | tests/acceptance/test_question_bot_unit.py:227 |
| tests/acceptance/test_question_bot_unit.py:229 | qb:363 realpath equality -> `token == STALE_SCRIPT` (rejected alternative: text compare) | tests/acceptance/test_question_bot_unit.py:211 (called from line 233) |
| claim tests/acceptance/test_question_bot_unit.py:229 a unit naming the plugin through a symlink | qb:363 realpath equality -> `token == STALE_SCRIPT` | tests/acceptance/test_question_bot_unit.py:211 (called from line 233) |
| claim tests/acceptance/test_question_bot_unit.py:229 is rewritten | qb:392 `write_unit(...)` -> `(...)` (no write) | tests/acceptance/test_question_bot_unit.py:211 (called from line 233) |
| claim tests/acceptance/test_question_bot_unit.py:229 and reloaded | qb:393 `if call(... "daemon-reload")[0]:` -> `if False:` | tests/acceptance/test_question_bot_unit.py:234 |
| tests/acceptance/test_question_bot_unit.py:233 | qb:363 realpath equality -> `token == STALE_SCRIPT` | tests/acceptance/test_question_bot_unit.py:211 (called from line 233) |
| tests/acceptance/test_question_bot_unit.py:234 | qb:393 `if call(... "daemon-reload")[0]:` -> `if False:` | tests/acceptance/test_question_bot_unit.py:234 |
| tests/acceptance/test_question_bot_unit.py:236 | qb:392 fallback `os.environ.get("PATH", "")` -> `""` | tests/acceptance/test_question_bot_unit.py:242 |
| claim tests/acceptance/test_question_bot_unit.py:236 a stale unit without a path line | qb:391 insert `if b"PATH=" not in old: return` (no rewrite without a PATH line) | tests/acceptance/test_question_bot_unit.py:211 (called from line 241) |
| claim tests/acceptance/test_question_bot_unit.py:236 gets the current path | qb:392 fallback `os.environ.get("PATH", "")` -> `"/usr/bin:/bin"` | tests/acceptance/test_question_bot_unit.py:242 |
| tests/acceptance/test_question_bot_unit.py:241 | qb:391 insert `if b"PATH=" not in old: return` | tests/acceptance/test_question_bot_unit.py:211 (called from line 241) |
| tests/acceptance/test_question_bot_unit.py:242 | qb:392 fallback `os.environ.get("PATH", "")` -> `""` | tests/acceptance/test_question_bot_unit.py:242 |
| tests/acceptance/test_question_bot_unit.py:244 | qb:393 reload result ignored: `call(... "daemon-reload")` then `if False:` | tests/acceptance/test_question_bot_unit.py:248 |
| claim tests/acceptance/test_question_bot_unit.py:244 a failed reload | qb:393 reload result ignored: `call(...)` then `if False:` | tests/acceptance/test_question_bot_unit.py:248 |
| claim tests/acceptance/test_question_bot_unit.py:244 puts the stale unit back | qb:395-396 the `with open(UNIT_FILE, "wb") as f: f.write(old)` restore deleted (rejected alternative: rewritten file left in place) | tests/acceptance/test_question_bot_unit.py:250 |
| claim tests/acceptance/test_question_bot_unit.py:244 and the next start retries | qb:382-384 `if old is None or os.path.exists(<STATE>/reload-failed): return`, then create that marker (attempt the rewrite once) | tests/acceptance/test_question_bot_unit.py:211 (called from line 256) |
| tests/acceptance/test_question_bot_unit.py:248 | qb:393 reload result ignored | tests/acceptance/test_question_bot_unit.py:248 |
| tests/acceptance/test_question_bot_unit.py:249 | qb:397 `err(f"systemctl --user daemon-reload failed after` -> `err(f"reloading systemd failed after` | tests/acceptance/test_question_bot_unit.py:249 |
| tests/acceptance/test_question_bot_unit.py:250 | qb:395-396 restore deleted | tests/acceptance/test_question_bot_unit.py:250 |
| tests/acceptance/test_question_bot_unit.py:251 | qb:398 insert `call("systemctl", "--user", "restart", UNIT)` before `sys.exit(1)` | tests/acceptance/test_question_bot_unit.py:251 |
| tests/acceptance/test_question_bot_unit.py:252 | qb:398 insert `wrapper = launch(registered())` and a write of it to `PIDFILE` before `sys.exit(1)` | tests/acceptance/test_question_bot_unit.py:252 |
| tests/acceptance/test_question_bot_unit.py:256 | qb:382-384 attempt-once marker | tests/acceptance/test_question_bot_unit.py:211 (called from line 256) |
| tests/acceptance/test_question_bot_unit.py:257 | qb:393 insert an extra `call("systemctl", "--user", "daemon-reload")` before the checked one | tests/acceptance/test_question_bot_unit.py:257 |
| tests/acceptance/test_question_bot_wrapper.py:338 | qb:94 `subprocess.call([...], pass_fds=(fd,))` -> `subprocess.call([...])` | tests/acceptance/test_question_bot_wrapper.py:345 |
| claim tests/acceptance/test_question_bot_wrapper.py:338 a start after the wrapper was killed | qb:94 `pass_fds=(fd,)` dropped (the orphaned bot loses the lock once its wrapper dies) | tests/acceptance/test_question_bot_wrapper.py:345 |
| claim tests/acceptance/test_question_bot_wrapper.py:338 starts no second bot | qb:434-435 after the `running (pid ...)` line, Popen a second `<venv>/bin/python <root>/bot/run.py <boards>` in its own session, write its pid to `PIDFILE`, sleep 1 s, then return | tests/acceptance/test_question_bot_wrapper.py:345 |
| tests/acceptance/test_question_bot_wrapper.py:339 | qb:479 `print(f"started (pid` -> `print(f"begun (pid` | tests/acceptance/test_question_bot_wrapper.py:339 |
| tests/acceptance/test_question_bot_wrapper.py:344 | qb:435 `return` -> `sys.exit(3)` | tests/acceptance/test_question_bot_wrapper.py:344 |
| tests/acceptance/test_question_bot_wrapper.py:345 | qb:94 `pass_fds=(fd,)` dropped | tests/acceptance/test_question_bot_wrapper.py:345 |
| tests/acceptance/test_question_bot_wrapper.py:349 | qb:95-98 `except FileNotFoundError: rc = 127 / except OSError: rc = 126` -> `finally: pass` (the launch error escapes) | tests/acceptance/test_question_bot_wrapper.py:360, subtest [missing] |
| claim tests/acceptance/test_question_bot_wrapper.py:349 a bot that cannot be launched | qb:95-98 except clauses -> `finally: pass` (rejected alternative: the wrapper exits on a launch error) | tests/acceptance/test_question_bot_wrapper.py:360, subtest [missing] |
| claim tests/acceptance/test_question_bot_wrapper.py:349 is logged with the shell's code | qb:96 `rc = 127` -> `rc = 1` | tests/acceptance/test_question_bot_wrapper.py:360, subtest [missing] |
| claim tests/acceptance/test_question_bot_wrapper.py:349 and the wrapper keeps the lock | qb:96 insert `fcntl.flock(fd, fcntl.LOCK_UN)` after `rc = 127` | tests/acceptance/test_question_bot_wrapper.py:362, subtest [missing] |
| tests/acceptance/test_question_bot_wrapper.py:353 | qb:96 `rc = 127` -> `rc = 1` | tests/acceptance/test_question_bot_wrapper.py:360, subtest [missing] |
| tests/acceptance/test_question_bot_wrapper.py:353 | qb:98 `rc = 126` -> `rc = 127` | tests/acceptance/test_question_bot_wrapper.py:360, subtest [not executable] |
| tests/acceptance/test_question_bot_wrapper.py:355 | qb:479 `print(f"started (pid` -> `print(f"begun (pid` | tests/acceptance/test_question_bot_wrapper.py:355, subtest [missing] |
| tests/acceptance/test_question_bot_wrapper.py:360 | qb:96 `rc = 127` -> `rc = 1` | tests/acceptance/test_question_bot_wrapper.py:360, subtest [missing] |
| tests/acceptance/test_question_bot_wrapper.py:361 | qb:100 insert `if rc in (126, 127): os._exit(0)` before `time.sleep(10)` (logs, then exits) | tests/acceptance/test_question_bot_wrapper.py:361, subtest [missing] |
| tests/acceptance/test_question_bot_wrapper.py:362 | qb:96 insert `fcntl.flock(fd, fcntl.LOCK_UN)` after `rc = 127` | tests/acceptance/test_question_bot_wrapper.py:362, subtest [missing] |
| tests/acceptance/test_question_bot_wrapper.py:364 | qb:178 `if pid:` -> `if False:` (stop signals nothing) | tests/acceptance/test_question_bot_wrapper.py:364, subtest [missing] |

## Model mutations

These are model transitions, not listed items. The predicate code in `test_question_bot_model.py` has no assertion lines. Each was run in the same scratch, one at a time, and reset the same way.
- Bare start, exit 0 instead of 1: qb:256-257 changed to `print(...)` and `sys.exit(0)`. `test_question_bot_model.QuestionBotModel.test_py_no_boards_start_bare` fails ("(state='no-boards')"). The same break leaves `test_sh_no_boards_start_bare` passing, since that test runs the archived `.sh`.
- Bare start, the line on stdout with exit 1: qb:256 `err(` changed to `print(`. `test_py_no_boards_start_bare` fails with "stdout: expected 0 line(s), got 1".
- Lost lock, the loser writes `bot.signature`: a `SIGFILE` write inserted after qb:466 `if wrapper is None:`. `test_py_idle_lost_lock` fails with "is_running is false after the input".
- Lost lock, the loser writes `bot.pid`: its own pid written after qb:466. `test_py_idle_lost_lock` fails with "is_running is false after the input". Its teardown also failed with "a bot still holds bot.lock after teardown": the overwritten `bot.pid` hid the holder's wrapper from `kill_bots`. I killed that holder's group by the pid I recorded from `ps` (group 23344, the test's `.sh` wrapper and its `sleep 300`).
- Teardown (criterion: dropping the group kill fails a model test): at `tests/acceptance/test_question_bot_model.py:115`, `os.killpg(pid, signal.SIGKILL)` was replaced by appending the pid to a file. `test_py_idle_start` fails at the `self.fail("a bot still holds bot.lock after teardown")` line, which is line 119 at the tip (120 under the break). I killed the leaked group 24160 by its recorded pid.
- After the last break, `ps` shows no test bot (`sleep 300` or `-I -c` wrapper) left. The one `bot/run.py` running is the owner's real bot, which I did not touch.

## Codegen, build, lint

- `codegen` and `build` are not set.
- `commands.lint` through `run.sh` at the tip: exit 0. shellcheck was present, so no skip note.
- `test_allow_coverage.py` 20 OK and `test_load_budget.py` 8 OK, as part of lint.
- Diff check: this pass touches only the six files listed and the ticket. No lockfile, cache, or reformatting changes.

## Invariant check

- **No owner answer is lost**: upheld.
  - `stop` still sends SIGTERM to the wrapper's group.
  - The wrapper now survives a launch error with the lock held, where before it exited and freed the lock.
  - An in-unit start still restarts nothing.
  - `bot/run.py` is not touched in this pass.
- **Rules agree across agents**: no prompt changed in this pass.
- **Plugin paths stay portable**: no prompt changed.
- **State upgrades are never skipped**: no state format or layout change.
- **Merging stays gated**: no `gh` call.

## Unverified assumptions added to the ticket

- "a `daemon-reload` that exits non-zero leaves the user manager on the unit it loaded before, so putting the old unit bytes back leaves file and manager in agreement". The fake is the stub's `STUB_RELOAD_FAIL`, which exits 1 for `daemon-reload`.

## Defects fixed in code this ticket adds or changes

These are the Re-spec 2 items:
- `rewrite_stale_unit` skipped the rewrite inside the unit. Tests: `RewriteOnEveryStartPath.test_a_start_inside_the_unit_with_no_bot_rewrites` and `RewriteDetails.test_a_start_inside_the_unit_with_a_mismatched_bot_rewrites_and_exits_1_without_a_restart`.
- The path match compared text. Test: `RewriteDetails.test_a_unit_naming_the_plugin_through_a_symlink_is_rewritten_and_reloaded`.
- The rewrite wrote the invoking PATH. Tests: `StaleUnitRows...:79` and `RewriteDetails.test_a_stale_unit_without_a_path_line_gets_the_current_path`.
- A failed reload left the rewritten file in place. Test: `RewriteDetails.test_a_failed_reload_puts_the_stale_unit_back_and_the_next_start_retries`.
- The wrapper died on a missing or non-executable venv python. Test: `LaunchErrors`.
- Model: no bare `start`, and the lost-lock `to` did not read the records. Fixed with the `start-bare` transitions and `records_name_the_holder`.

## Out-of-scope findings

None new. The earlier `[follow-up ENG-305]` quirks in ENG-305-implementer-5.md still stand.

## Verdict
verdict: needs_review
tip: 9b389c83ace1a3f70a46b667a89561cf89ad832f
