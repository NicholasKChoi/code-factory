# ENG-117 review 17

- Branch `eng-117-lock-sh-wait`, tip `797a0efe7cd325d1837855f7d4cbf9c454b20ca4`, base `origin/main` (merge base 46aff3a). Full review against the ticket after Re-spec 5. Risk high.
- Scratch: `worktrees/review-eng-117-lock-sh-wait`, removed after this report.

## Verdict: REQUEST CHANGES

There is one blocking finding, and it is text only. The code, tests and the other prose pass.

## Blocking findings

1. `scripts/lock.sh:23-24` - contract (text) - The header says `yield-requested` exits "2 on bad arguments; prints nothing". The exit-2 paths do print to stderr. I ran both in a scratch state dir: with no argument it prints `usage: lock.sh yield-requested <PROJECT_DIR>`, and with `CODE_FACTORY_LOCK_LEASE=x` it prints `lock.sh: CODE_FACTORY_LOCK_LEASE must be a positive integer, got 'x'` (from `positive_int`). This is a doc sentence the diff adds that the code contradicts, and it misleads a caller who separates stdout from stderr.
   - Direction: replace lines 23-24 with exactly these lines:
     ```
     #       Exit 0 when a live yield request exists for the project, 3 when none does; neither prints
     #       anything. Exit 2, with a usage line or error on stderr, on bad arguments or a
     #       $CODE_FACTORY_LOCK_LEASE that is not a positive integer. The request is
     #       drive-<hash>.yield beside the lock files; it is
     ```
     That is four lines in total. Lines 25-28 stay as they are.
   - Facts the replacement keeps: exit 0 means a live request exists; exit 3 means none does; exit 2 means bad arguments; nothing is printed on 0 or 3; the request is `drive-<hash>.yield` beside the lock files. The defect is "prints nothing" for exit 2, so that is the only fact that changes.

## Spec gaps

None blocking. See note 1 on the ticket Type.

## Acceptance criteria

| Criterion | Verdict | Evidence |
|---|---|---|
| Live drive holder, short timeout: exit 3, `HELD ` naming the holder, lock file unchanged, no takeover | pass | lock.sh:130-133 prints the last `out` and exits 3. `test_times_out_on_a_live_drive_holder_without_taking_it` asserts `HELD drive `, `owner loop-1`, `read_lock() == before`, 2 attempts and 1 stderr line. Mutation M22 (`--force` on timeout) was caught. |
| Releases mid-wait: `ACQUIRED`, waiter is owner with its mode; sync on the first-refusal line; not yet acquired at that point | pass | `wait_blocked` reads the first stderr line, asserts the `WAITING` prefix and `owner loop-1`, and checks the lock owner is still `loop-1`. `test_acquires_once_the_holder_releases_mid_wait` checks `(bob, review)`. |
| Lease lapses mid-wait: acquires; fails on a shared lease clock | pass | Each attempt is a fresh `bash lock.sh acquire` (lock.sh:109), so the python `epoch` is per process. The test renews `renewedEpoch` to now under `LEASE=3`, so only a per-attempt clock sees the lapse. M2 was caught. |
| No lock: first attempt acquires, no yield request; timeout 0 makes one attempt and exits 3 | pass | `test_acquires_a_free_lock_on_the_first_attempt` (1 attempt, empty stderr, no yield file); `test_timeout_zero_makes_one_attempt`. M20 and M21 were caught. |
| Release between the last sleep and the deadline is still acquired | pass | With poll 100 and timeout 2, nap = `left` (lock.sh:134-136), so the next attempt is the deadline attempt and `left <= 0` only after it. `test_final_attempt_at_the_deadline_acquires`; M3 was caught. |
| Drive pass, or an interactive holder: `HELD`, exit 3 at once, no yield request | pass | The lock.sh:115 condition runs before any `touch`. In `test_held_at_once_unless_an_interactive_caller_waits_on_a_drive`, both rows use timeout 600 with a 5 s bound, and check 1 attempt, empty stderr and no yield file. M4, M5 and M31 were caught. |
| Yield request live while blocked; removed after acquire, timeout, other exit and signal; aged is absent; fresh with no waiter is present | pass | The trap at lock.sh:119-124 is set before the first `touch` at 125. `assert_yield_cleared` checks `yield_requested() == 0` before it acts, and file absence after. `test_yield_request_lives_for_one_lease_after_its_last_write` covers missing, fresh, and 60 s old (`os.utime`). M6, M7, M8, M11, M12 and M25-27 were caught. |
| Lease shorter than poll: request stays live past one lease | pass | lock.sh:138 caps nap at `lease*500` ms. `test_sleep_is_capped_at_half_the_lease` uses lease 2 and poll 100, renews the holder for 3 s, then checks the request. M9 was caught. |
| `status` and `phase` finish while the waiter is blocked | pass | The wait branch returns before `exec 8>`/`flock 8` (lock.sh:162-163) and never opens the mutex. In `test_other_calls_run_while_waiting`, nap = min(60 s, 30 s cap) and each call has a 10 s bound. M1 was caught. |
| Child exit other than 0/3: non-zero, not 3, no `ACQUIRED`, no retry | pass | lock.sh:114 `(( rc == 3 )) \|\| exit "$rc"`. `test_other_acquire_exit_stops_the_wait` (mutex as a directory, 1 attempt) and `..._cleared_after_another_acquire_exit`. M10 was caught. |
| Same-owner waiter gets `ACQUIRED` at once with the mode updated | pass | `test_holder_reacquires_at_once_with_the_new_mode` |
| No owner: exit 2 with acquire's message; usage errors; exit-table rows; `wait` rejected with a pinned code | pass | lock.sh:96-100. The exit-code table has 11 new rows, including `wait is not a subcommand` (exit 2, M18). `test_no_owner_passes_acquires_message_through` compares stderr with plain acquire's. |
| `--wait` under a drive owner writes a `drive` kind lock | pass | `test_drive_owner_writes_a_drive_lock`; M24 was caught. |
| drive-loop ends before the next pass on a live request, not otherwise, and not on a lapsed one; the log names it; the lock is free | pass | The check is at drive-loop.sh:191, the top of the iteration. `YieldTest.test_request_raised_during_a_pass_ends_the_loop_after_it` has rows for no request, live, older than the lease, and live with an answer queued. It asserts pass 1 ran, the pass count, the log reason and `assert_lock_free`. D1, D1b and D4 were caught. |
| A yielded loop with a queued `rerun` does not restart, `rerun` survives, the lock is free; a live request at start runs no pass | pass | The check runs before `rm -f "$rerun"` (197), and `!yielded` guards the re-exec (266). The queued row checks that `rerun` exists and `len(out) == 1`; `test_live_request_at_start_runs_no_pass` covers the start case. D2, D3 (seen as a timeout) and D5 were caught. |
| Pre-existing cases keep their assertions and pass; other subcommands unchanged | pass (assertions checked by reading; pass status from the implementer's run) | The exit-code table only gained a fifth column, set to `None` on the old rows, and every returncode assertion is kept. Only the stub and env setup changed in test_drive_loop.py. The python body changed only in the unknown-command usage line, which still exits 2. The implementer ran test_lock and test_drive_loop: 45 OK. |
| `bash -n` and `shellcheck -S warning` pass | pass | I ran `commands.lint` through run.sh: exit 0 with shellcheck 0.9.0 present. |
| manage.md: `--wait` in the background, continue on `ACQUIRED`, no owner offer, no Question board exception | pass | A diff of manage.md against origin/main shows only the example, the one new line, the other-exit clause, and the Fresh-session sentence. The Question board text and the owner-questions paragraph match the base, and Auto-upgrade step 1 is unchanged. |
| guide.md and README list no `wait` subcommand; the guide says `acquire --wait` waits for a running drive | pass | guide.md:294-299 and 415-418; README has no `lock.sh` mention. |
| No INVARIANTS.md regressions | pass | See below. |

## Invariants touched

- Rules agree across agents: holds. manage.md Manager lock, Auto-upgrade step 1 (which points at Manager lock), Fresh-session loop and pipelines/milestone.md:84 all agree. `commands/managers.md` and `commands/upgrade.md` use only `status`, which is unchanged. hooks/register.ts uses `renew`/`status`/`end`, also unchanged.
- Merging stays gated: holds. The diff adds no `gh` call.
- Plugin paths stay portable: holds. The example uses `$L`.
- State upgrades are never skipped: not touched. The yield file is a runtime file in the per-user XDG state dir, not the state clone, and no REPO.md field changed.
- No owner answer is lost: not touched. Bot code is unchanged, and the yielded loop keeps the `rerun` file.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so this section was skipped.

## Non-blocking notes

1. The ticket Type is Chore, but it adds behavior the owner sees (`--wait`, the yield stop). Review 10 left this as a note, and I do the same for its reasons: standalone offers only Bug or Chore, every pre-existing behavior and assertion is unchanged, and an acceptance spec is edited, so acceptance-test runs anyway (report 11 exists). Engine gap: there is no standalone type for an additive feature.
2. commands/manage.md:120. Read with the new example, "Pass `--force`" may lead a session to run `... --wait --force`, which exits 2 by design and then hits the new "report the error and stop" clause. The ticket keeps the base text, so this is not a finding. A later edit could say "plain `acquire` with `--force`".
3. scripts/control.py:262-263 reads the last `HH:MM stopped` log line. A yielded loop shows as "before pass N: an interactive session is waiting for the manager lock", which reads fine.
4. lock.sh:67-71 hashes the path through a `python3 -c` call. drive-loop.sh:55 does the same with `realpath | sha1sum | cut -c1-16`. Both give the same key, so this is fine, but a reader would see two ways to compute it.
5. Bash 4: I confirmed by reading that `EPOCHREALTIME` is gone. The clock is `date +%s%N`, and the other constructs used (`${!1:-$2}`, `10#`, background `wait`) are bash 4 safe. I did not run it under a real bash 4.
6. Waiter-versus-new-drive livelock is bounded. If the bot starts a `--from-answer` loop between a yield release and the waiter's next attempt (at most 5 s), that loop takes the lock, sleeps through its debounce, then yields before its first pass. The waiter only waits longer; it never loses correctness.
7. The test helpers `state_file`/`yield_path` hash `s.project` without `realpath`. This holds on Linux temp dirs; on a symlinked TMPDIR they would miss the file. That is pre-existing fixture behavior, noted only.

## Linter

`commands.lint` through run.sh: exit 0 and no output. shellcheck 0.9.0 was present.

## Conventions

- lock.sh: the new shell branch follows the script's style (`set -euo pipefail`, `lock.sh:` stderr prefix, sibling call via `bash "${BASH_SOURCE[0]}"` as at lock.sh:159).
- drive-loop.sh: the log line shape `HH:MM stopped ...` matches drive-loop.sh:235 and 248. The `yielded` flag follows the `status`/`skipped` counters.
- test_lock.py follows the exemplar. It uses the `LockCase` helpers, puts arguments in the exit-code table, factors repeated setup into `wait_blocked`, `count_attempts` and `assert_yield_cleared`, and uses subTest tables for the held-at-once rows, poll validation and yield liveness. No three blocks differ only in input and expected value.
- Hygiene: there are no ticket or question ids or process history in the code, tests or CHANGELOG.
- LESSONS: the script contract (stdout, exits, callers) is in the header, and `allow.sh:50` already covers `lock.sh *`. No destructive step depends on an unchecked command. I re-read the CHANGELOG entry against the whole branch diff, and every clause holds.

## Doc claims checked

Every item in the implementer's Doc claims list holds against the code, except the `yield-requested` "prints nothing", which is finding 1. I also checked:
- the lock.sh comments at 147-148 (millisecond clock) and 139 (background sleep);
- the drive-loop.sh comment at 190;
- manage.md:115, 122-123 and 1102;
- guide.md:294-299 and 415-418;
- CHANGELOG.md:5-16.
All of these hold.

## Correctness

- Argument parsing (lock.sh:96-102) rejects `--force` on either side of `--wait`, a missing mode or project, a 5th argument, and non-integer timeouts. `--wait` given with an empty string falls back to 3600, which is harmless.
- `if out=$(...); then ... else rc=$?` passes the child's code through. Every exit after the first refusal runs the EXIT trap, which removes the yield file and kills the background sleep. A TERM during `wait "$sleeper"` runs `exit 143` at once.
- Deadline arithmetic: one attempt at timeout 0, and exactly one final attempt at the deadline. The nap is never 0 (`left > 0`, cap at least 500 ms).
- drive-loop.sh: the yielded exit leaves `status` at 0 and releases the lock through the existing EXIT trap. The re-exec block is skipped. renew and release are serialized by the mutex, so the killed renewer cannot bring the lock file back after release.
- No leaked handle or lock. The wait branch never opens fd 8.

## Review checklist (REPO.md)

- Every diff: no REPO.md field or state-format change, `${CLAUDE_PLUGIN_ROOT}` respected, rules consistent (above), CHANGELOG entry present.
- Engine prompts: the manager runs the step through the existing `$L`. In a headless drive pass, `--wait` returns at once (same owner gets `ACQUIRED`; anyone else gets `HELD`). It asks no question and writes only to the XDG state dir that lock.sh already uses.
- Scripts: the usage header matches the parsing and exit codes, except finding 1. There are no git commands, no staging, and no destructive step beyond `rm -f` of the waiter's own yield file. drive-loop is started by the bot, but the yield check adds no PATH or env reliance beyond the existing `bash "$lock_sh"` calls.
- Bot, Hook, Shared code: not touched.

## Coverage

I reviewed the full diff `origin/main...HEAD`: scripts/lock.sh, scripts/drive-loop.sh, commands/manage.md, docs/guide.md, CHANGELOG.md, tests/acceptance/fixture.py, test_lock.py and test_drive_loop.py. I also read every `lock.sh` caller in agents/, commands/, pipelines/, hooks/, bot/ and scripts/, plus control.py's drive-log parser.

I ran no acceptance tests, per my role; pass status comes from the implementer's run and mutation record. I ran `lock.sh yield-requested` twice in a scratch state dir to confirm finding 1. There is no UI, so no inspection ran (`commands.preview` is empty). No review bot is configured. I did not use LSP, since these are shell, Python test and prompt files.
