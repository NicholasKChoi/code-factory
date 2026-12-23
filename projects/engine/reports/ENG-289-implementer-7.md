# ENG-289 implementer report 7

- Ticket: `tickets/ENG-289-port-lock.md` (Port lock.sh to lock.py), first pass.
- Branch: `eng-289-port-lock`, base `origin/main` at `5351180519d178bd78d64707de780835537982d9`.
- Tip: `308a279479bbf2c300c8e97af48331b545bb3571`.
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-289-port-lock`.
- Commits, in the design's port order:
  1. `9fbe8fc` test: the model and its test (`models/lock.json`, `test_lock_model.py` without the origin check), passing on the live `lock.sh`. Before `lock.py` existed I ran the model test on the live `.sh`, and every transition passed.
  2. `86f2889` feat: `lock.py`, callers, tests, and the deletion of `lock.sh`.
  3. `308a279` test: drops guard assertions in the new lock tests that no break can fail.

The work is done and every other check is green. Two pre-existing tests that the ticket says stay unchanged fail once `lock.sh` is deleted. Per the rule, I changed no assertion in them, so the verdict is `needs_spec`. See Gap.

## Gap

- `tests/acceptance/test_allow.py:299` (`AllowMergeTest.test_merge_keeps_existing_entries_adds_both_forms_and_a_rerun_is_byte_identical`) asserts that `allow.py` emits `Bash(bash {SCRIPTS}/lock.sh *)`. `tests/acceptance/test_allow_coverage.py:239-242` (`test_allowed_or_uncalled_exempt_entry_is_stale`) expects the exempt name `lock.sh` to count as allowed, because a rule for it exists in `self.rules()` (the live plugin's rules). Both tests fail at the tip. The design (Allow rules) and `scripts/allow.py` emit the `.sh` rule only "while `scripts/<name>.sh` exists". So Scope item 3's "the `allow` table emits both the `.sh` and `.py` forms, so that rule stays emitted" is false once `lock.sh` is gone, and criterion 86 ("pass unchanged after `scripts/lock.sh` is deleted") cannot hold for these two tests. Proposed fix: let the port edit these two sample sites. In `test_allow.py:299`, assert the `.py` rule `Bash(python3 {SCRIPTS}/lock.py *)`, or name a script whose `.sh` still exists. In `test_allow_coverage.py:239-242`, use `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/lock.py x` with exempt key `lock.py` (expected `["gone.sh", "lock.py"]`). Then drop both from criterion 86's left-alone list. [mechanical]

## Files touched

- `scripts/lock.py`: new. Port of `lock.sh`: the wait loop, the yield file, lanes, and the heredoc as the module body.
- `scripts/lock.sh`: deleted.
- `tests/acceptance/models/lock.json`: new. Stateful model: 7 states, 27 inputs, exits 0, 1, 2, 3, 128.
- `tests/acceptance/test_lock_model.py`: new. `LockModel(ModelCase)` and `ModelOriginTest`.
- `tests/acceptance/test_lock.py`: runner switched to `lock.py`, name constants renamed, outside-the-waiter attempt counter, signal rows, and new classes `MixedMutexTest`, `OldStateFileTest`, `CodeRepoCallTest`.
- `commands/manage.md`, `commands/managers.md`, `commands/upgrade.md`, `pipelines/milestone.md`, `references/manage/merge.md`: call lines `bash .../lock.sh` became `python3 .../lock.py`, and prose names `lock.py`.
- `scripts/agent-phase.sh`: `python3 "$here/lock.py" phase`, and the header names `lock.py`.
- `scripts/upgrade-plan.sh`: `python3 "$scripts/lock.py" status`, the header, and both messages name `lock.py`.
- `scripts/drive-loop.sh`: header and comments only. Call resolution and the check list are unchanged.
- `scripts/control.py`, `scripts/design-ahead.py`, `scripts/drive-end.py`, `scripts/run-pass.py`: docstrings and messages name `lock.py`. `run-pass.py` also adds `"lock"` to `PORTED`.
- `bot/run.py`, `bot/board.py`: docstrings, log lines, and comments name `lock.py`. The function `lock_sh` keeps its name.
- `hooks/register.ts`: header comments name `lock.py`.
- Tests switched to `lock.py`: `test_agent_phase.py`, `test_control.py`, `test_design_ahead.py`, `test_design_ahead_model.py`, `test_drive_end.py`, `test_drive_end_sweep.py`, `test_drive_loop.py`, `test_run_pass.py`, `test_take_request.py`, `test_upgrade_plan.py`, `bot/tests/test_discord.py`.

## Pre-existing tests edited

The ticket rule for all of these is Scope item 3 ("every test that runs, copies, stubs, or asserts text naming `lock.sh` switches to `lock.py`"), plus criteria 75, 76, 82, 83, and 85.

- `test_lock.py`:
  - `LockCase.lock` and `start_wait` run `lock.py`.
  - The `WAITING` and `WAIT_USAGE` constants, the `Waiter` docstring and message, and the `usage: lock.py`, `lock.py: no owner:`, and `lock.py yield-requested` assertions name `lock.py`.
  - `test_other_calls_run_while_waiting` runs `lock.py`.
  - `count_attempts` is now a `sitecustomize` on `PYTHONPATH` that logs every Python process's argv. It counts `lock.py acquire` runs without `--wait` (Scope item 3, attempt counter). The expected counts did not change.
  - `test_yield_request_cleared_after_a_signal` became a table over SIGTERM 143, SIGINT 130, and SIGHUP 129 (criterion 76).
- `test_drive_end.py`:
  - `hold_lock` and `lock` run `lock.py`.
  - The `plugin_copy` stub is now a `lock.py` that logs its argv and execs `bash -c <text>`.
  - Message assertions read `drive-end.py: lock.py status `.
  - `broken_flock` became `broken_mutex`, which makes `manager.mutex` a directory. A `flock` shim on PATH no longer reaches the lock, since `lock.py` calls flock(2) itself.
- `test_drive_end_sweep.py`:
  - The docstring and the `lock.py <verb> failed` text are renamed.
  - The copy list is now `lock.py`, `plugin.py`, `code-repo.py`.
  - `broken_flock` became `broken_mutex`, for the same reason as in `test_drive_end.py`.
- `test_drive_loop.py`:
  - The stub's `lock_status` step, `YieldTest.assert_lock_free`, `DeferredDriveTest.hold`, and the lease case run `lock.py`. `WATCH_LOCK_SH` is now `WATCH_LOCK` (`python3`).
  - The `LOCK_PY` stand-in execs the real `lock.py` (`REAL_LOCK_PY`). The hidden copy holds `lock.py`, `plugin.py`, `code-repo.py`.
  - `FLOCK_STUB` became `RELEASE_STUB`, a `python3` shim that queues the rerun on `plugin.py exec lock release`. The old shim hooked the `flock` command, which `lock.sh` ran and `lock.py` does not.
  - `as_form("lock", "sh")` now writes a working `lock.sh` stand-in (`LOCK_SH`, which execs the real `lock.py`) instead of an empty script. The copy no longer holds a real `lock.sh` to keep.
  - No assertion changed.
- `test_upgrade_plan.py`: `COPIED` names `lock.py` and `plugin.py`, the failing stub is a `lock.py`, and the assertion reads `lock.py status`.
- `test_control.py`: the runner, `assertIn("lock.py status")` at :202, and the regex at :643.
- `test_run_pass.py`: the runner, and the stub `run` command strings use `python3 .../lock.py`.
- `test_design_ahead.py`, `test_design_ahead_model.py`, `test_agent_phase.py`, `test_take_request.py`: the runner, and the copy lists add `plugin.py`.
- `bot/tests/test_discord.py`:
  - `LOCK_SH` became `LOCK` (`lock.py`). `scripts_dir` copies `lock.py`, `plugin.py`, `code-repo.py`, and the holder runner runs `sys.executable LOCK`.
  - The `lock-stub` in `test_a_failed_lock_read_does_not_hold_the_request_back` is a Python `lock.py`.
  - `test_lock_sh_returns_the_sh_then_the_py_added_beside_it` is unchanged.
  - These cases skip locally because discord.py is not installed (Tooling gaps), so they are unverified here and run in CI.

## Readers of a `lock.sh`-naming line (criterion 83, 88)

I searched `scripts/`, `bot/`, and `hooks/` for any parser of `lock.sh ...` text: `grep -rn 'lock\\\?\.\|lock\['` and `grep -rn 'lock status'`. None found. The messages are error text that people read and tests assert. `hooks/register.ts` throws `lock status failed`, which names no extension. So no reader needed a both-spellings change.

## Tests run

- `python3 scripts/test-parallel.py` at the tip: 127/129 modules pass. Two fail: `test_allow` and `test_allow_coverage`, each in the single case named under Gap.
- `test_lock.py`: 46 tests pass. Invariants it encodes:
  - every subcommand keeps its exits and lines;
  - `--wait` makes one `lock.py acquire` process per attempt, counted from outside the waiter;
  - the yield request is removed on success, timeout, another exit, and TERM/INT/HUP (143/130/129);
  - a flock(2) holder, whether the archived `lock.sh` inside its critical section or a direct `fcntl.flock`, blocks `lock.py acquire` until it lets go;
  - lock files written by either script are read, phased, renewed, and released by the other;
  - lock, lane, and yield file names match the archived script's through a symlinked project path;
  - `code-repo.py` runs as a subprocess: its argv and stdout are recorded in the lock, and its failure exit passes through.
- `test_lock_model.py`: 235 tests (117 transitions × `sh` and `py`, plus the origin check) pass. The `sh` impl runs the archived `lock.sh` at `5351180`.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 163 run, OK, 66 skipped (no discord.py locally; Tooling gaps).
- No acceptance spec beyond these suite files was run on its own. `commands.acceptanceSetup` is empty, and I ran the edited files as single modules with `python3 -m unittest <module>` from `tests/acceptance`.

## Mutation checks

Built from `bash scripts/mutation-items.sh <task checkout> origin/main` at the tip:
`at 308a279479bbf2c300c8e97af48331b545bb3571 64377453d2f84e7b`

`tests/acceptance/models/lock.json` is skipped by the script ("unrecognized test file kind"). The model's transitions are generated tests, so the criterion 74 breaks are listed under the table.

The checks ran in the `mutate-ENG-289` scratch:
- Created with `checkout.sh scratch "$PROJECT_DIR" mutate-ENG-289 eng-289-port-lock eng-289-port-lock` at `308a279`. The task checkout had no uncommitted change, so nothing was copied in.
- Provisioning: none needed (stdlib only, no lockfile, `commands.codegen` and `commands.acceptanceSetup` empty).
- Each break was one exact-text replacement in the scratch, followed by one `python3 -m unittest <ids>` run from `<scratch>/tests/acceptance`. I read the failing frames in the test file.
- After each break: `git checkout -- <file>` (or removal of a created file), then `git status --porcelain`, which was empty every time.
- `tree-record.py` on the task checkout before the scratch was created and after it was removed printed no status lines and `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times. The two match.

Stated choices, each broken with the rejected alternative:
- flock(2), not `lockf`: row 603.
- The real path, not the unresolved one: rows 683 and 687, and the claim rows for 675.
- One process per attempt, not an in-process retry: criterion break below.
- The final attempt at the deadline, not skipping it: criterion break below.
- The `.py` spelling in messages, not the base's `.sh`: rows 202, 643, 249, 258, 251, 566, 189.

Legend: `L` is `scripts/lock.py` and `T` is `tests/acceptance/test_lock.py`.

| item | break (file:line, change) | failing assertion |
|---|---|---|
| tests/acceptance/test_control.py:202 | scripts/control.py:83 `Failed("lock.py status", ...)` -> `Failed("lock.sh status", ...)` (the base spelling) | tests/acceptance/test_control.py:202 |
| tests/acceptance/test_control.py:643 | scripts/control.py:83 `"lock.py status"` -> `"lock.sh status"` | tests/acceptance/test_control.py:643 |
| tests/acceptance/test_drive_end.py:249 | scripts/drive-end.py:114 `f"lock.py status {project} failed: ..."` -> `f"lock.sh status ..."` | tests/acceptance/test_drive_end.py:249 |
| tests/acceptance/test_drive_end.py:258 | scripts/drive-end.py:112 `f"lock.py status {project} did not return ..."` -> `f"lock.sh status ..."` | tests/acceptance/test_drive_end.py:258 |
| tests/acceptance/test_lock.py:251 | L:78 `LANE_USAGE = "usage: lock.py ...` -> `"usage: lock.sh ...` | tests/acceptance/test_lock.py:251 |
| tests/acceptance/test_lock.py:471 | L:185 `(signal.SIGTERM, 143)` -> `(signal.SIGTERM, 0)`, which fails only the SIGTERM row; `(signal.SIGINT, 130)` -> `1` fails only SIGINT; `(signal.SIGHUP, 129)` -> `1` fails only SIGHUP | tests/acceptance/test_lock.py:445 (called from line 472) |
| tests/acceptance/test_lock.py:566 | L:323 `"lock.py: no owner:` -> `"lock.sh: no owner:` | tests/acceptance/test_lock.py:566 |
| tests/acceptance/test_lock.py:603 | L:262 `fcntl.flock(fd, fcntl.LOCK_EX)` -> `fcntl.lockf(fd, fcntl.LOCK_EX)` (rejected alternative: a POSIX lock) | tests/acceptance/test_lock.py:603 |
| tests/acceptance/test_lock.py:607 | L:349 `print("ACQUIRED")` -> `print("GOT")` | tests/acceptance/test_lock.py:607 |
| tests/acceptance/test_lock.py:620 | L:262 `fcntl.flock` -> `fcntl.lockf` | tests/acceptance/test_lock.py:603 (called from line 641) |
| claim tests/acceptance/test_lock.py:620 lock.py waits | L:262 `fcntl.flock` -> `fcntl.lockf` | tests/acceptance/test_lock.py:603 (called from line 641) |
| claim tests/acceptance/test_lock.py:620 while the old lock.sh is inside its critical section | L:257 `"manager.mutex"` -> `"manager.mutex2"` (a different file than the old script locks) | tests/acceptance/test_lock.py:603 (called from line 641) |
| tests/acceptance/test_lock.py:641 | L:262 `fcntl.flock` -> `fcntl.lockf` | tests/acceptance/test_lock.py:603 (called from line 641) |
| tests/acceptance/test_lock.py:643 | L:257 `"manager.mutex"` -> `"manager.mutex2"` | tests/acceptance/test_lock.py:603 (called from line 647) |
| claim tests/acceptance/test_lock.py:643 lock.py waits | L:262 `fcntl.flock` -> `fcntl.lockf` | tests/acceptance/test_lock.py:603 (called from line 647) |
| claim tests/acceptance/test_lock.py:643 while a direct flock holds the mutex | L:257 `"manager.mutex"` -> `"manager.mutex2"` | tests/acceptance/test_lock.py:603 (called from line 647) |
| tests/acceptance/test_lock.py:647 | L:262 `fcntl.flock` -> `fcntl.lockf` | tests/acceptance/test_lock.py:603 (called from line 647) |
| tests/acceptance/test_lock.py:659 | L:360 `" ".join(self.args[1:])` -> `"_".join(...)` | tests/acceptance/test_lock.py:667 |
| claim tests/acceptance/test_lock.py:659 a lock one script writes | L:349 `print("ACQUIRED")` -> `print("GOT")`, which fails only the `py writes` row | tests/acceptance/test_lock.py:664 |
| claim tests/acceptance/test_lock.py:659 is read | L:394 `print(json.dumps(lock))` -> `print(json.dumps({**lock, "owner": "zed"}))` | tests/acceptance/test_lock.py:665 |
| claim tests/acceptance/test_lock.py:659 renewed | L:387 `self.save(path, lock, phase_update=False)` -> `self.save(path, {**lock, "owner": "zed"}, ...)` | tests/acceptance/test_lock.py:671 |
| claim tests/acceptance/test_lock.py:659 phased | L:360 `" ".join` -> `"_".join` | tests/acceptance/test_lock.py:667 |
| claim tests/acceptance/test_lock.py:659 and released | L:374 `os.remove(path)` -> `pass` | tests/acceptance/test_lock.py:673 |
| claim tests/acceptance/test_lock.py:659 by the other | L:360 `" ".join` -> `"_".join` fails only `sh writes`; L:349 `"ACQUIRED"` -> `"GOT"` fails only `py writes` | tests/acceptance/test_lock.py:667 |
| tests/acceptance/test_lock.py:663 | `sh writes` row: L:360 `" ".join` -> `"_".join` (only that row fails); `py writes` row: L:349 `"ACQUIRED"` -> `"GOT"` (only that row fails, at 664) | tests/acceptance/test_lock.py:667 |
| tests/acceptance/test_lock.py:664 | L:349 `print("ACQUIRED")` -> `print("GOT")` | tests/acceptance/test_lock.py:664 |
| tests/acceptance/test_lock.py:665 | L:394 status prints `{**lock, "owner": "zed"}` | tests/acceptance/test_lock.py:665 |
| tests/acceptance/test_lock.py:666 | L:364 phase's final `return 0` -> `return 3` | tests/acceptance/test_lock.py:666 |
| tests/acceptance/test_lock.py:667 | L:360 `" ".join` -> `"_".join` | tests/acceptance/test_lock.py:667 |
| tests/acceptance/test_lock.py:669 | L:300 `self.epoch - lock.get("renewedEpoch", 0) < self.lease` -> `True` (a lapsed lease counts as live) | tests/acceptance/test_lock.py:669 |
| tests/acceptance/test_lock.py:670 | L:388 `renew_or_end`'s `return 0` -> `return 1` | tests/acceptance/test_lock.py:670 |
| tests/acceptance/test_lock.py:671 | L:387 renew saves `{**lock, "owner": "zed"}` | tests/acceptance/test_lock.py:671 |
| tests/acceptance/test_lock.py:672 | L:375 `print("RELEASED")` -> `print("RELEASED.")` | tests/acceptance/test_lock.py:672 |
| tests/acceptance/test_lock.py:673 | L:374 `os.remove(path)` -> `pass` | tests/acceptance/test_lock.py:673 |
| tests/acceptance/test_lock.py:675 | L:282 `project = os.path.realpath(project)` -> `os.path.abspath(project)` (rejected alternative: the unresolved path) | tests/acceptance/test_lock.py:683 |
| claim tests/acceptance/test_lock.py:675 lock file names match | L:282 `realpath` -> `abspath` | tests/acceptance/test_lock.py:683 |
| claim tests/acceptance/test_lock.py:675 lane file names match | L:283 `("-" + self.lane ...)` -> `("-lane-" + self.lane ...)` | tests/acceptance/test_lock.py:683 |
| claim tests/acceptance/test_lock.py:675 yield file names match | L:122 `real = strict_realpath(project)` -> `real = os.path.abspath(project)` | tests/acceptance/test_lock.py:687 |
| claim tests/acceptance/test_lock.py:675 for a symlinked project | L:282 `realpath` -> `abspath` (equal to realpath for a path without a symlink) | tests/acceptance/test_lock.py:683 |
| tests/acceptance/test_lock.py:679 | L:350 acquire's `return 0` after `print("ACQUIRED")` -> `return 3` | tests/acceptance/test_lock.py:679 |
| tests/acceptance/test_lock.py:680 | L:333 insert `if self.lane: return 3` at the start of `acquire` | tests/acceptance/test_lock.py:680 |
| tests/acceptance/test_lock.py:682 | L:388 `renew_or_end`'s `return 0` -> `return 1` | tests/acceptance/test_lock.py:682 |
| tests/acceptance/test_lock.py:683 | L:282 `realpath` -> `abspath` | tests/acceptance/test_lock.py:683 |
| tests/acceptance/test_lock.py:687 | L:122 `strict_realpath(project)` -> `os.path.abspath(project)` | tests/acceptance/test_lock.py:687 |
| tests/acceptance/test_lock.py:701 | L:251 `return done.stdout.rstrip("\n")` -> `return ""` | tests/acceptance/test_lock.py:720 |
| claim tests/acceptance/test_lock.py:701 acquire records what code_repo.py prints | L:251 `return done.stdout.rstrip("\n")` -> `return ""` | tests/acceptance/test_lock.py:720 |
| claim tests/acceptance/test_lock.py:701 and stops with its failure | L:250 `sys.exit(exit_status(done.returncode))` -> `sys.exit(1)` | tests/acceptance/test_lock.py:715 |
| tests/acceptance/test_lock.py:715 | L:250 `sys.exit(exit_status(...))` -> `sys.exit(1)` | tests/acceptance/test_lock.py:715 |
| tests/acceptance/test_lock.py:716 | L:248 add `stderr=subprocess.DEVNULL` to the code-repo run | tests/acceptance/test_lock.py:716 |
| tests/acceptance/test_lock.py:717 | L:249 on code-repo failure, write `manager-x.json` before `sys.exit` | tests/acceptance/test_lock.py:717 |
| tests/acceptance/test_lock.py:719 | L:251 insert `print(done.stdout.rstrip("\n"))` before the return (code-repo's stdout leaks to the caller) | tests/acceptance/test_lock.py:719 |
| tests/acceptance/test_lock.py:720 | L:251 `return ""` | tests/acceptance/test_lock.py:720 |
| tests/acceptance/test_lock.py:722 | L:245 `plugin.script_cmd("code-repo", project)` -> `plugin.script_cmd("code-repo")` | tests/acceptance/test_lock.py:722 |
| tests/acceptance/test_lock_model.py:228 | create `scripts/lock.sh` | tests/acceptance/test_lock_model.py:229 |
| claim tests/acceptance/test_lock_model.py:228 the live sh is gone | create `scripts/lock.sh` | tests/acceptance/test_lock_model.py:229 |
| claim tests/acceptance/test_lock_model.py:228 and the py exists | delete `scripts/lock.py` | tests/acceptance/test_lock_model.py:230 |
| tests/acceptance/test_lock_model.py:229 | create `scripts/lock.sh` | tests/acceptance/test_lock_model.py:229 |
| tests/acceptance/test_lock_model.py:230 | delete `scripts/lock.py` | tests/acceptance/test_lock_model.py:230 |
| tests/acceptance/test_run_pass.py:1012 | scripts/run-pass.py:1212 `self.script("lock", "release", ...)` -> `pass` | tests/acceptance/test_run_pass.py:1012 |
| tests/acceptance/test_run_pass.py:1187 | scripts/run-pass.py:1212 release call -> `pass` | tests/acceptance/test_run_pass.py:1187 |
| tests/acceptance/test_run_pass.py:1200 | scripts/run-pass.py:1212 release call -> `pass` | tests/acceptance/test_run_pass.py:1200 |
| tests/acceptance/test_upgrade_plan.py:189 | scripts/upgrade-plan.sh:40 `lock.py status failed` -> `lock.sh status failed` | tests/acceptance/test_upgrade_plan.py:189 |

Criterion breaks outside the item list, all run in the same scratch:
- Criterion 74, a documented exit changed: `L:364`, NOT HELD's `return 3` -> `return 1`. `test_lock_model.LockModel.test_py_phase_from_free` fails ("exit code", modelcheck.py:371).
- Criterion 74, the HELD line: `print("HELD " ...)` -> `print("HOLD " ...)`. `test_py_acquire_from_held_other` fails (stdout pattern, modelcheck.py:375).
- Criterion 74, release keeps a lapsed lock: `(lock is None or self.mine(lock) or not self.live(lock))` -> `(lock is None or self.mine(lock))`. `test_py_release_from_lapsed` fails ("is_free is false", modelcheck.py:381).
- Criterion 76, in-process retry: `Wait.attempt` calls `main(["acquire", ...])` in-process with stdout redirected. `test_acquires_a_free_lock_on_the_first_attempt` (T:395, 0 != 1) and `test_timeout_zero_makes_one_attempt` (T:405) fail. `test_times_out_on_a_live_drive_holder_without_taking_it` errors with a timeout, because the in-process attempt keeps the mutex.
- Criterion 76, the final attempt skipped: `time.sleep(...)` is preceded by `if left <= self.poll * 1000: print(out); return 3`. `test_final_attempt_at_the_deadline_acquires` (T:412) and `test_times_out...` (T:365, 1 != 2) fail.

## Codegen, build, lint

- `codegen` and `build`: not set.
- `lint`:
  - `bash -n` passes on all `scripts/*.sh` and `migrations/*.sh`.
  - `python3 -m py_compile` passes on `bot/*.py`, `scripts/*.py` (including `lock.py`), and `tests/acceptance/*.py`, and also on `bot/tests/*.py`.
  - `shellcheck -S warning` reports 0 findings.
  - `test_load_budget.py` passes.
  - `migration-check.py` exits 0.
  - `test_allow_coverage.py` fails in `test_allowed_or_uncalled_exempt_entry_is_stale` (Gap). The full lint chain stops there.

## Doc claims

- `scripts/lock.py` module docstring: the `lock.sh` header verbatim, with each `lock.sh` changed to `lock.py`. I generated it by stripping `# ` from `lock.sh` lines 2-59 and replacing the name.
- "realpath(1) without options: every component but the last must exist." (`lock.py:strict_realpath`): the head is resolved with `os.path.realpath(..., strict=True)` and must be a directory, and the last component is resolved non-strict.
- "An unresolvable path hashes the empty string rather than failing the call." (`lock.py:yield_file`): `real = ""` in the `except OSError` branch.
- "acquire --wait: one `lock.py acquire` subprocess per attempt, so nothing is held between them." (`lock.py:Wait`): `attempt` runs `subprocess.run(plugin.script_cmd("lock", "acquire", ...))`.
- "A signal during an attempt ends the wait once that attempt has returned." (`lock.py:Wait.on_signal`, `attempt`): the handler sets `pending` while `in_attempt` is true, and `attempt` exits with it after `subprocess.run` returns.
- "Serializes check-then-write across callers. flock(2), the lock flock(1) takes, so any flock(1) holder of the file and this script exclude each other; a POSIX lock (lockf) would not." (`lock.py:take_mutex`): `fcntl.flock(fd, LOCK_EX)`. `MixedMutexTest` passes, and fails under the `lockf` break.
- "The read-modify-write of the lock files, run while the mutex is held." (`lock.py:Locks`): `main` calls `take_mutex` before `Locks(...).run`.
- `drive-loop.sh`: "Each lock call resolves the lock script at that call." and "Runs lock, resolved to whichever form exists at each call, ..." (`drive-loop.sh:lock_cmd` = `plugin.py exec lock`, which resolves `.py` then `.sh` per call).
- `test_lock_model.py` docstring: the precedence order matches `LockModel.classify`, and "Locks are written as JSON directly" matches `build` and `write_lock`.
- `test_lock.py`:
  - "A holder that never reaches its critical section leaves lock.py free to finish, which fails below." is true because `assert_waits_for` asserts `TimeoutExpired`.
  - "The old script keys its yield file as it keys its lock files." matches `lock.sh` `yield_file` and `path_for`, both the sha1 of the realpath cut to 16.
- `test_drive_end.py` and `test_drive_end_sweep.py`: `broken_mutex` "Makes every lock call that takes the mutex fail" is `lock.py:take_mutex`'s exit 1 on a directory.
- Prompt and comment renames (`lock.sh` -> `lock.py`): every site is a call or a name of the script that `lock.py` now is.

## Invariant check

- Merging stays gated: no gh call added.
- No owner answer is lost: `bot/` changes are text only, and the lock reads keep their timeouts (`LOCK_READ_TIMEOUT`, `LOCK_TIMEOUT` unchanged).
- Rules agree across agents: every prompt mention of the lock script now names `lock.py`. `grep -rn lock.sh commands agents pipelines references` finds no match.
- Plugin paths stay portable: prompt calls use `${CLAUDE_PLUGIN_ROOT}/scripts/lock.py`.
- State upgrades are never skipped: no `REPO.md` field, state format, or layout change. Lock, lane, and yield file names and their JSON shape are unchanged (`OldStateFileTest`).

## Unverified assumptions added

None. The tests use the real flock(2), the real archived `lock.sh`, and a real `sitecustomize` import, and fake no external behavior.

## Defects fixed in code this ticket adds or changes

None found beyond the port.

## Out-of-scope findings

- `CONTEXT.md` Key surfaces still says "Manager lock files written by `scripts/lock.sh`". This is state-dir text for the manager to update on merge.
- `run-pass.py`'s `<name> exit N` text for a `lock` call is never printed, because every `lock` call passes `check=False`. Adding `"lock"` to `PORTED` therefore has no observable output, and no test can assert it.

## Verdict
verdict: needs_spec
tip: 308a279479bbf2c300c8e97af48331b545bb3571
reason: test_allow.py:299 and test_allow_coverage.py:239-242 assert lock.sh allow rules that allow.py emits only while scripts/lock.sh exists; the ticket says both stay unchanged and pass after the deletion, which cannot hold (proposed mechanical fix under Gap)
