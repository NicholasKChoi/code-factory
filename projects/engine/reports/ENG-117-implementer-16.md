# ENG-117 implementer report 16 (rework against Re-spec 5)

- Ticket: ENG-117, risk high
- Branch: eng-117-lock-sh-wait (local only, not pushed)
- Tip: 797a0efe7cd325d1837855f7d4cbf9c454b20ca4 (one new commit on 70da424)
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-117-lock-sh-wait
- checkout.sh task: reused, exit 0, tip unchanged (70da424 before and after), so no own-commit check needed. Local tip equalled origin/eng-117-lock-sh-wait before the call, so the own-commit list was empty.
- Branch base is 46aff3a. origin/main (80aabff) is one commit ahead and touches none of these files.

## Interrupted-pass review
- The uncommitted edits held most of Re-spec 5 for lock.sh, drive-loop.sh and both test files.
- They also held one defect, most likely left behind by the interrupted mutation run: `exec 8> "$state/manager.mutex"; flock 8` sat just before `if $waiting; then`. That line made the waiter hold the mutex, so its own child acquire deadlocked. I removed it, and the wait branch now never opens the mutex.
- I removed the untracked `.mut/` directory. I recreated it for this pass's mutation script and removed it again before committing.
- manage.md, guide.md and CHANGELOG.md still held the old `wait` / owner-offer text. I rewrote all three (below).
- One test fix: rows in `test_held_at_once_unless_an_interactive_caller_waits_on_a_drive` now release the holder, stop the waiter and remove the yield file in a `finally` block. Before this, a failed row left the lock held, so the next row failed in its setup.

## Files touched (branch vs 46aff3a)
- scripts/lock.sh: adds `acquire ... --wait [timeout]` as a shell branch before the mutex is taken. Each attempt is a separate child `lock.sh acquire`. Also adds the drive-kind / drive-pass decision, the `drive-<hash>.yield` request with traps that remove it, the `yield-requested` subcommand, and a millisecond clock from GNU `date` (not `EPOCHREALTIME`). The sleep is the smallest of the poll interval, the time left and half the lease; it runs in the background so a TERM is handled at once. Header and python usage line updated. The `wait` subcommand is gone.
- scripts/drive-loop.sh: the yield check is the first thing in each pass iteration, before `rm -f "$rerun"`. On a live request it logs the stop, breaks and sets `yielded`, and a yielded loop skips the rerun re-exec. Header updated.
- commands/manage.md: the example is `$L acquire $PROJECT_DIR <mode> --wait`; a new line says to run it with `--wait` in the background and continue on `ACQUIRED`; the HELD bullet gains the other-exit clause; Fresh-session loop gains the yield sentence. The owner offer and both Question board exception edits are back to the base text. The Auto-upgrade step is unchanged.
- docs/guide.md: the subcommand list drops `wait` and adds `yield-requested`; a sentence on `acquire --wait`; the drive-loop prose gains the yield stop.
- CHANGELOG.md: one Unreleased entry for `acquire --wait`, `yield-requested` and the loop's yield stop, replacing the `wait` entry.
- tests/acceptance/fixture.py: `CODE_FACTORY_LOCK_POLL` in REMOVED_VARS (unchanged this pass).
- tests/acceptance/test_lock.py: the `Popen` helper and LockWaitTest reworked to `acquire --wait` against a drive holder; exit-code table rows for `--wait`; yield-request tests; the half-lease cap test; the held-at-once table.
- tests/acceptance/test_drive_loop.py: the stub can write an aged yield file and a rerun file during a pass; YieldTest table plus the start-with-live-request case.

## Tests run
- `python3 -m unittest test_lock test_drive_loop` from tests/acceptance (single-file invocation derived from `commands.acceptance`), under `timeout 500`: 45 tests, OK.
- `commands.unit`: 114 tests, OK (37 skipped because discord.py is absent).
- `commands.lint` (bash -n on all scripts, py_compile, `shellcheck -S warning`): clean. `bash -n` and shellcheck pass on lock.sh and drive-loop.sh specifically.
- No codegen or build commands are set.
- Not run under a real bash 4 (none installed). The clock uses `date +%s%N` and no bash-5-only variable.

Invariants the tests encode:
- The waiter never takes a live holder's lock.
- No mutex is held across the sleep.
- Each attempt uses a fresh lease clock.
- A final attempt is made at the deadline.
- Only an interactive caller against a drive holder waits.
- The yield request is written while blocked, removed on every exit path, and reported absent once it is one lease old.
- The sleep is capped at half the lease.
- A non-0/3 child exit stops the wait at once.
- The loop yields only between passes, before the rerun file is removed, and never re-execs after a yield.

## Pre-existing tests edited
- test_lock.py `LockExitCodeTest.test_exit_codes`: rows gained a fifth column (start of stderr, None = not checked). The old `wait without owner` row became `--wait` rows, and the `test_argument_errors_print_the_wait_usage` rows moved into this table. Scope 6 allows this: "rows for the argument errors move to `acquire --wait`". Every existing row keeps its returncode assertion.
- test_lock.py LockWaitTest: the tests that existed on the branch switched from `wait` to `acquire --wait` and from an ALICE holder to a DRIVE holder. Scope 6 allows this: "`LockWaitTest` [is] reworked to `acquire --wait`. Each test of waiting needs a live drive-kind holder".
- No base test_lock.py or test_drive_loop.py case had an assertion changed.

## Doc claims (each checked against the code)
- lock.sh header: "acquire that, from an interactive session (CODE_FACTORY_DRIVE_PASS not 1) refused by a live drive-loop holder (the "HELD drive ..." line), waits for the loop to hand the lock over." Source: lock.sh wait branch, `[[ ${CODE_FACTORY_DRIVE_PASS:-} == 1 || $out != "HELD drive "* ]]`.
- lock.sh header: "Against any other holder, or under a drive pass, it is plain acquire: "HELD ..." (exit 3) at once." Source: the same branch, which prints `$out` and exits 3.
- lock.sh header: "Each attempt is a separate `lock.sh acquire` run; nothing is held between them." Source: `out=$(bash "${BASH_SOURCE[0]}" acquire "$1" "$2")`, and no `exec 8>` in the branch.
- lock.sh header: "Stderr: one line on the first refusal naming the holder, then one every 60 seconds with the time waited." Source: `note_at` logic with an increment of 60000 ms.
- lock.sh header: "The timeout is whole seconds (default 3600); at the deadline one last attempt is made." Source: `timeout=${4:-3600}`; the loop attempts before the `left <= 0` check.
- lock.sh header: "The sleep between attempts is the smallest of $CODE_FACTORY_LOCK_POLL (positive integer seconds, default 5), the time left, and half of $CODE_FACTORY_LOCK_LEASE." Source: the `nap` computation and `positive_int CODE_FACTORY_LOCK_POLL 5`.
- lock.sh header, yield-requested: "Exit 0 when a live yield request exists for the project, 3 when none does, 2 on bad arguments; prints nothing." Source: the yield-requested branch. A bad CODE_FACTORY_LOCK_LEASE also exits 2, via positive_int.
- lock.sh header: "live while its mtime is less than $CODE_FACTORY_LOCK_LEASE seconds old"; "A waiter removes it when it exits"; "the first to exit removes it until the other's next attempt writes it again." Sources: the `(( now - mtime < lease ))` check, the EXIT trap `rm -f "$yield"` plus the HUP/INT/TERM traps, and `touch "$yield"` on every refused attempt. A SIGKILL skips the trap, and the lease rule covers that case.
- lock.sh header: "(hash: the first 16 hex digits of the SHA-1 of the project's real path, as drive-loop.sh keys its drive-<hash>.* files)". Sources: `path_for`, `yield_file`, and drive-loop.sh `key=$(printf '%s' "$project" | sha1sum | cut -c1-16)`, where project is the realpath.
- drive-loop.sh header: "A live yield request ... ends the loop before its next pass, or before its first, with exit 0; the running pass and any retry or usage-limit sleep finish first, and the loop does not restart for a queued answer, which stays queued for the next start." Sources: the check at the top of the for loop before `rm -f "$rerun"`, `status` is still 0, and `!yielded` guards the re-exec.
- manage.md, guide.md and CHANGELOG sentences are quoted in the diff and match the same code paths. The guide's "Against an interactive holder, or from a drive pass, it stops on `HELD` at once like `acquire`" rests on the same lock.sh condition.

## Mutation checks
All breaks were applied by a script to lock.sh or drive-loop.sh, one at a time. Each file was restored in a `finally`, and `git diff --stat scripts/` was confirmed unchanged after every batch. Every break was undone.
- M1, waiter takes the mutex across its sleep (around `wait "$sleeper"`): test_other_calls_run_while_waiting fails in both rows, [status] and [phase], on "blocked behind the waiter".
- M2, attempts reuse the first child's result (stands in for a shared lease clock): test_acquires_once_the_lease_lapses_mid_wait fails, (3, HELD) != (0, ACQUIRED).
- M3, give up when the next sleep reaches the deadline (no final attempt): test_final_attempt_at_the_deadline_acquires fails, (3, HELD) != (0, ACQUIRED).
- M4, the drive-pass condition is dropped: the held-at-once row [drive pass waiting on a drive holder] fails with "waited on a holder it must not wait for".
- M5, the kind condition is dropped: row [interactive caller waiting on an interactive holder] fails with the same message.
- M6, no `touch "$yield"`: test_yield_request_cleared_after_acquiring fails its first `yield_requested()==0` check (3 != 0); test_sleep_is_capped_at_half_the_lease fails (3 != 0).
- M7, the EXIT trap does not rm the yield file: all four cleared-after tests fail on assertFalse(exists).
- M8, no TERM trap: cleared_after_a_signal fails on its exit-code expectation (-15).
- M9, no lease cap on the sleep: test_sleep_is_capped_at_half_the_lease fails (3 != 0).
- M10, a non-0/3 child exit is treated as HELD: test_other_acquire_exit_stops_the_wait fails ("3 unexpectedly found in (0, 3)"); cleared_after_another_acquire_exit fails on expect(code).
- M11, liveness multiplied by 1000: lives_for_one_lease row [one lease old] fails (0 != 3); drive-loop row [request older than the lease] fails (1 != 2 passes).
- M12, a fresh request is reported absent: row [fresh] fails (3 != 0).
- M12b, a missing file is reported present: row [missing] fails (0 != 3).
- M13, a progress line on every attempt: times_out test fails on the one-stderr-line assertion (2 != 1).
- M14, loose timeout regex: exit-code rows non-numeric, decimal, negative and "--wait then --force" fail (0 != 2).
- M15, `$# -le 5`: row "--wait with an argument after the timeout" fails (0 != 2).
- M17, the `$2 != --*` check is dropped: row "--force in the mode's place" fails (0 != 2).
- M18, `wait` is accepted with exit 0: row "wait is not a subcommand" fails (0 != 2).
- M19, child stderr is dropped: row "--wait without owner" fails its stderr-prefix check; test_no_owner_passes_acquires_message_through and test_acquire_stderr_reaches_the_caller_on_success fail.
- M20, the yield file is written before the first attempt: test_acquires_a_free_lock_on_the_first_attempt fails on assertFalse(exists), and both held-at-once rows fail on the same check.
- M21, deadline plus 1 s: timeout_zero fails (2 != 1 attempts); times_out fails (3 != 2).
- M22, `--force` acquire before the timeout HELD: times_out fails on `read_lock() == before`.
- M23, child mode fixed to `build`: release_mid_wait fails on (owner, mode); holder_reacquires fails on mode.
- M24, child run without CODE_FACTORY_LOCK_OWNER: test_drive_owner_writes_a_drive_lock fails on (owner, kind).
- M25, M26 and M27 (`trap - EXIT` on the acquired, timeout and other-exit paths): only the matching cleared_after_* test fails, each on assertFalse(exists).
- M28, poll `< 0`: row [0] fails (0 != 2).
- M29, loose poll regex: rows [0.5] and [soon] fail (1 != 2).
- M30, the usage function exits 0: all nine `--wait` usage rows fail (0 != 2). These include "--wait alone", "--wait without mode" and "--force then --wait", which are guarded by more than one check and so cannot be broken alone.
- M31, an extra stderr line before the decision: both held-at-once rows fail on (attempts, stderr) == (1, "").
- M32, the at-once branch does not print HELD: both held-at-once rows fail on startswith("HELD ").
- M33, the timeout branch does not print HELD: times_out and timeout_zero fail on startswith.
- D1, no yield check: YieldTest rows [live request] and [live request with an answer queued] fail (2 != 1 passes); test_live_request_at_start_runs_no_pass fails (1 != 0).
- D1b, the check always fires after pass 1: rows [no request] and [request older than the lease] fail (1 != 2).
- D2, `rm -f "$rerun"` before the check: row [live request with an answer queued] fails on the rerun-file-exists assertion.
- D3, `!yielded` removed (re-exec after a yield): row [live request with an answer queued] fails by the drive call's own subprocess timeout. The restarted loop finds the live request and the surviving rerun file and re-execs itself without end. This is the failure the criterion targets, but it shows up as a timeout, not on the `len(out) == 1` assertion.
- D4, no log line: the yielded rows fail on the log-names-the-yield check; start_runs_no_pass fails on its log check.
- D5, the yield path keeps the lock (EXIT trap only kills the renewer): all three yield cases fail in assert_lock_free (HELD != ACQUIRED).
- Not broken by any mutation: precondition assertions (`" pass 1: ok "` in the log, `waiter.proc.poll() is None`, `read_lock()["owner"] == "loop-1"` in the cap test, the `startswith(WAITING)` / "owner loop-1" checks in the wait_blocked helper). They assert the setup the test depends on.

## Invariant check
- Rules agree across agents: I grepped agents/, commands/, pipelines/, references/, docs/, README.md, scripts/, bot/ and hooks/ for `lock.sh wait`, `$L acquire` and `manager lock held`. The only lock-acquire statement is manage.md Manager lock (updated), and the Auto-upgrade step points at it. The guide and the drive-loop.sh header agree with the script.
- Merging stays gated: no `gh pr` step added.
- Plugin paths stay portable: manage.md uses `$L`.
- State upgrades: no REPO.md field change. The yield file is a runtime file in the per-user state dir (`~/.local/state/code-factory`), not in the factory state clone, so no migration is needed.

## Unverified assumptions added
None. Real `flock`, real `touch`/mtime and real child processes are used throughout. No fake stands in for an external behavior.

## Out-of-scope findings
- scripts/drive-loop.sh: `kill "$renewer"` kills the renewer subshell but not its running `sleep 20`, which is orphaned (reparented to init) for up to 20 s after every loop ends. This is visible after each test run. The behavior exists at the base too.

## Processes
- No test processes remain except those orphaned `sleep 20` children, which exit on their own within 20 s.
- PIDs 749450/749475 (and their `sleep 20`) are the owner's live drive loop for this project, not started by me, and were left alone.

## Status
needs_review
