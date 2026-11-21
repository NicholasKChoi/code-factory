# ENG-117 implementer report (9)

- Ticket: ENG-117 `lock.sh wait`
- Branch: `eng-117-lock-sh-wait`, tip `e8e7e4c` (one commit on `origin/main` 46aff3a)
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-117-lock-sh-wait`
  (new checkout, so no own-commit check applied)
- Status: **needs_review**

## Files touched

- `scripts/lock.sh`: new `wait` branch in the shell before `exec 8>` / `flock 8` (and before the `code-repo.sh` call); header entry; final `usage:` line lists `wait`.
- `commands/manage.md`: Manager lock gets the `wait` example via `$L`, the in-session wait offer, the stated Question board exception and reason, the timeout (script default 300 s, Bash timeout 360000 ms), and the handling of exit codes. Load state paragraph and Question board section name the offer as the other exception. The Owner questions paragraph ("The board is the default channel ... Only when `questionBoard` is false") now says "(Question board, which names the exceptions). Apart from those, only when ...". The ticket did not name this paragraph. I changed it so it no longer contradicts the exceptions (Rules agree across agents).
- `docs/guide.md`: subcommand list adds `wait`, plus one sentence on what it does.
- `CHANGELOG.md`: one `## Unreleased` bullet.
- `tests/acceptance/fixture.py`: `CODE_FACTORY_LOCK_POLL` added to `REMOVED_VARS`, so an inherited value cannot change test timing.
- `tests/acceptance/test_lock.py`: `Waiter` helper (background `Popen`, stderr read line by line through a reader thread, process group killed in cleanup); `LockCase.start_wait`; new `LockWaitTest` (14 tests); 5 new rows in `LockExitCodeTest.test_exit_codes`.

## Design notes

- Each attempt is `bash "${BASH_SOURCE[0]}" acquire "$1" "$2"`, a child process with the same environment. The child takes and drops the mutex and computes its own `epoch` and repo. `wait` never opens `manager.mutex`.
- Decisions use the child's exit code. 0: print the child's stdout (`ACQUIRED`) and exit 0. 3: retry. Any other code: exit with that code at once and print nothing to stdout. The child's stderr is not captured, so it reaches the caller in every case.
- Deadline clock: `EPOCHREALTIME` in microseconds, which needs bash 5. My first version used `$SECONDS`, which ticks at wall-second boundaries and can end a wait up to about 1 s early. One full-file run failed on it (likely `timeout=1` making only one attempt). With microseconds, each sleep is `min(poll, time remaining)`, so the final attempt lands at the deadline. After the switch, 3 full runs and a 15x loop of the three timing-sensitive tests all passed.
- Default timeout is 300 s. Poll is `CODE_FACTORY_LOCK_POLL`, a positive integer, default 5. Any other value exits 2 with `lock.sh: CODE_FACTORY_LOCK_POLL must be a positive integer, got '<v>'`. A poll larger than the timeout is accepted.
- Argument checks happen in the shell: 2 or 3 arguments, non-empty path and mode, timeout matching `^[0-9]+$`. Otherwise it prints `usage: lock.sh wait <PROJECT_DIR> <mode> [timeout-seconds]` and exits 2. An extra argument (such as `--force`) also gets the usage line. The owner is not checked here; the child's no-owner message and exit 2 pass through.

## Tests run

- `cd tests/acceptance && python3 -m unittest test_lock`: 29 tests, OK. Ran 3 times on the final code plus the 15x loop above.
- `python3 -m unittest test_lock test_drive_loop`: 37 tests, OK. All pre-existing cases keep their assertions.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 114 tests, OK (37 skipped, discord.py absent locally).
- Acceptance spec edited: `tests/acceptance/test_lock.py`. Single-file command: `cd tests/acceptance && timeout 300 python3 -m unittest test_lock` (`acceptanceSetup` is empty). Result: OK. I did not run the whole suite.

What the new tests check (each maps to a criterion):

- `test_times_out_on_a_live_holder_without_taking_it`: exits 3 with `HELD ... owner alice`; the lock file is byte-for-byte unchanged; exactly 2 attempts with `timeout=1, poll=1` (the second is the deadline attempt); exactly one stderr line.
- `test_acquires_once_the_holder_releases_mid_wait`: the test syncs on the first-refusal stderr line, which must name alice. It then checks the lock is still alice's, releases it, and expects exit 0 with `ACQUIRED` and lock owner `bob`, mode `review`.
- `test_acquires_once_the_lease_lapses_mid_wait`: after the first-refusal line, the test sets `renewedEpoch` to now, with `LEASE=3` for the waiter. The lock then lapses only by the clock, so the test fails if attempts share one lease clock.
- `test_acquires_a_free_lock_on_the_first_attempt`: exit 0, `ACQUIRED`, empty stderr, 1 attempt, owner bob.
- `test_timeout_zero_makes_one_attempt`: exit 3, `HELD`, 1 attempt.
- `test_final_attempt_at_the_deadline_acquires`: `timeout=3, poll=100`. The holder releases after the first refusal, and the deadline attempt must acquire.
- `test_other_calls_run_while_waiting`: while the waiter sleeps (`poll=60`), the holder's `status` and `phase` each finish under a 10 s subprocess timeout with exit 0, and the waiter has not exited.
- `test_other_acquire_exit_stops_the_wait`: with `manager.mutex` made a directory, the wait makes 1 attempt, exits neither 0 nor 3, prints no `ACQUIRED`, and the child's `manager.mutex` error reaches stderr.
- `test_holder_reacquires_at_once_with_the_new_mode`: same owner gets `ACQUIRED`, mode becomes `review`.
- `test_acquire_stderr_reaches_the_caller_on_success`: the lapse warning passes through on success.
- `test_argument_errors_print_the_wait_usage`: covers no mode, non-numeric, decimal, negative, and an extra argument. Each exits 2 with `usage: lock.sh wait `, and no lock is written.
- `test_poll_interval_must_be_a_positive_integer`: `0`, `0.5`, and `soon` each exit 2, name the variable, and write no lock.
- `test_no_owner_passes_acquires_message_through`: `wait` stderr equals `acquire`'s no-owner stderr, and the exit is 2.
- `test_drive_owner_writes_a_drive_lock`: `CODE_FACTORY_LOCK_OWNER=loop-1`, `CODE_FACTORY_DRIVE_PASS=1` give owner `loop-1`, kind `drive`.
- Exit table rows: wait without owner, without mode, non-numeric, decimal, negative timeout; each expects 2.

Attempt counting uses `count_attempts()`. It puts a logging `bash` wrapper first on the fixture's `PATH`, which `wait`'s `bash ... acquire` call resolves through, and counts the logged `acquire` runs.

## Pre-existing tests edited

None. `test_exit_codes` only gained rows (Scope 5).

## Mutation checks

A throwaway driver applied each break to `scripts/lock.sh`, ran the named tests, and restored the file. After every run, `git diff --stat` showed the file back at the intended diff. The driver was deleted before commit. Every break below failed on the stated assertion.

| Break (lock.sh `wait` branch) | Test | Failing assertion |
|---|---|---|
| child gets `--force` | times_out | `returncode == 3` (0) |
| timeout path drops `printf "$out"` | times_out; timeout_zero | `stdout.startswith("HELD ")` |
| timeout prints `HELD x` | times_out | `"owner alice" in stdout` |
| timeout path force-acquires, then prints HELD | times_out | `read_lock() == before` |
| `left <= 1000000` (no deadline attempt) | times_out | `attempts() == 2` (1) |
| `first=0` removed (line every attempt) | times_out | one stderr line (2) |
| `left=0` (no retry) | release; lapse | `(code, stdout) == (0, ACQUIRED)` (3) |
| child mode hard-coded `build` | release; holder_reacquires | mode `review` |
| waiting line text shortened | release (`wait_blocked`) | `line.startswith(WAITING)` |
| waiting line without holder | release (`wait_blocked`) | `"owner alice" in line` |
| `--force` acquire before the waiting line | release (`wait_blocked`) | `read_lock()["owner"] == "alice"` |
| shared lease clock (python `epoch` from an env var that `wait` exports once) | lapse | `(code, stdout)` (3, timed out) |
| success drops `printf "$out"` | free, holder_reacquires, stderr_on_success, drive, lapse | stdout `ACQUIRED` |
| extra stderr line at loop start | free | stderr `""` |
| second acquire on success | free | `attempts() == 1` (2) |
| child run as `CLAUDE_CODE_SESSION_ID=ghost` | free; lapse | owner `bob` |
| deadline one second late | timeout_zero | `attempts() == 1` (2) |
| give up after the last sleep without a final attempt | final_attempt | `(code, stdout)` (3) |
| flock the mutex across the sleep | other_calls [status], [phase] | 10 s subprocess timeout expired |
| flock the mutex, sleep 5, exit 3 | other_calls [status], [phase] | `waiter.proc.poll() is None` (3) |
| `--force` acquire after the waiting line | other_calls [phase] | phase `returncode == 0` (3) |
| mutex replaced by a dir during the sleep | other_calls [status] | status `returncode == 0` (1) |
| other exit retried | other_exit | `attempts() == 1` (30) |
| other exit mapped to 0 / to 3 | other_exit | `returncode not in (0, 3)` |
| other exit echoes ACQUIRED | other_exit | `"ACQUIRED" not in stdout` |
| child stderr sent to /dev/null | other_exit; stderr_on_success; no_owner | `manager.mutex` in stderr; `lease lapsed` in stderr; stderr equal |
| other exit always `exit 1` | no_owner; exit table [wait without owner] | rc 2 |
| acquire's no-owner text changed (python `need`) | no_owner | control `startswith("lock.sh: no owner:")` |
| `-1` / `1.5` / `soon` accepted as timeout 0 (one break per row) | argument_errors [row]; exit table [row] | `returncode == 2` (0); `lock_files() == []` |
| `$# -le 3` dropped | argument_errors [extra argument] | `returncode == 2`; `lock_files() == []` |
| mode check dropped | argument_errors [no mode]; exit table [wait without mode] | rc 2 (1) |
| usage text names `acquire` | argument_errors (all 5 rows) | `startswith("usage: lock.sh wait ")` |
| poll `< 0` / `0.5` / `soon` accepted (one break per row) | poll [row] | `returncode == 2` (0); `lock_files() == []` |
| poll message text changed | poll (3 rows) | `"CODE_FACTORY_LOCK_POLL" in stderr` |
| child run with `CODE_FACTORY_LOCK_OWNER=` | drive | owner/kind `('loop-1','drive')` |

Removed because no break could fail them reliably:
- `waiter.proc.poll() is None` inside `wait_blocked`: an exit-after-first-line break still passed it, because the read races the exit.
- `stderr == ""` after a release: the release lands before a second refusal.
- An elapsed-time bound on the final-attempt test: `finish()`'s own timeout covers it.
- A `phase` read-back in the other-calls test: no `wait` break affects it.

The criterion "waiter had not yet acquired" is asserted by `read_lock()["owner"] == "alice"` after the first-refusal line.

## Doc claims

- lock.sh header, "Each attempt is a separate `lock.sh acquire` run, and the sleeps between attempts hold no lock": `wait` branch `bash "${BASH_SOURCE[0]}" acquire`, placed before `exec 8>`.
- "The timeout is whole seconds (default 300); at the deadline it makes one last attempt": `timeout=${3:-300}`, regex `^[0-9]+$`, and `nap` = min(poll, left).
- "The first refusal prints one stderr line naming the holder": the `first` flag and `${out#HELD }`.
- "Any other acquire exit stops the wait at once with that exit code": `(( rc == 3 )) || exit "$rc"`.
- "Bad arguments exit 2": `wait_usage` and the poll check.
- "`$CODE_FACTORY_LOCK_POLL` ... (positive integer, default 5)": `poll=${CODE_FACTORY_LOCK_POLL:-5}` and its check.
- lock.sh comment, "Microseconds (bash 5): a whole-second clock like $SECONDS ticks at wall-second boundaries, which can end the wait almost a second early": bash's `SECONDS` is integer seconds since shell start, and the flaky run above is the evidence.
- manage.md, "with no timeout argument, so the script's default of 300 seconds applies ... (360000 ms)": `timeout=${3:-300}`.
- manage.md, "It retries until the holder releases or its lease lapses. `ACQUIRED` ... `HELD <holder>` (exit 3, the wait timed out) ... Any other non-zero exit": the `wait` loop.
- manage.md, "no lock is held, nothing has been read or written yet": the Manager lock opening paragraph, which says every mode takes the lock before it reads or writes anything else.
- guide.md, "`wait` lets an interactive run that finds the lock held wait for it to free up, instead of stopping, when the owner chooses to": manage.md Manager lock.
- CHANGELOG bullet: each clause matches the lock.sh header, the code, and the manage.md change. I reread it against the whole branch diff.

## Pinned outputs

None.

## Bug ticket

Not applicable (Chore).

## Codegen, build, lint

- codegen and build: not set in REPO.md.
- lint (`commands.lint` via run.sh): exit 0, shellcheck present and clean.
- `bash -n scripts/lock.sh` and `shellcheck -S warning scripts/lock.sh`: clean.
- `git diff --stat origin/main` lists only the 6 files above; no tool-made changes.

## Invariant check

- Rules agree across agents: all four manage.md statements agree (Manager lock, Load state, Question board, and the Owner questions channel paragraph). Grep found no other statement of `HELD` handling or the board-only rule in `agents/`, `pipelines/`, or `references/`. manage.md Load state step 1 ("`HELD` stops the pass as Manager lock says") defers to Manager lock, so it stays true.
- Merging stays gated: `wait` runs no `gh` command.
- Plugin paths stay portable: the example uses `$L`, and no absolute path was added.
- State upgrades: no REPO.md field or state format change, so no migration.

## Unverified assumptions added

None. The ticket's flock assumption is exercised with real `flock` (`test_other_calls_run_while_waiting`). New runtime dependency, not faked: bash 5 `EPOCHREALTIME` (bash 5.2 locally; CI's ubuntu has bash 5). Under bash 4, `wait` fails with an unbound-variable error, exit 1. It never acquires there.

## Out-of-scope findings

None.

## Processes

The tests' waiters are process-group-killed in cleanup, and `pgrep -af "lock.sh wait"` shows nothing left running.
