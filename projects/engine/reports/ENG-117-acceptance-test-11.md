# ENG-117 acceptance-test report (11)

Verdict: PASS. No new tests written, no commit. Tip tested: e8e7e4cbf72e75d4c116224f810c5fc03c702a0f.

## Coverage judgment
The implementer's `LockWaitTest` and the new `LockExitCodeTest` rows in `tests/acceptance/test_lock.py` cover every
test-expressible acceptance criterion: live-holder timeout with unchanged lock file, mid-wait release (synchronized on the
first-refusal stderr line), lease lapse, free lock, timeout 0, deadline final attempt (poll above timeout),
status/phase while blocked, non-0/3 child exit (mutex as directory), same-owner re-acquire, no-owner message passthrough,
argument errors, drive owner. Nothing left uncovered, so I added nothing.

## Run
`python3 -m unittest discover -s tests/acceptance` (commands.acceptance, no setup configured): 542 tests, OK (198 s).
This includes all of test_lock.py and test_drive_loop.py.

## Mutation checks (on the implementer's tests; each break in scripts/lock.sh, then restored; `git diff --exit-code scripts/lock.sh` clean afterwards)
- Skip the final attempt after a full-length sleep: `test_final_attempt_at_the_deadline_acquires` failed.
- Remove the `rc == 3` guard so any exit retries: `test_other_acquire_exit_stops_the_wait` failed (ran the full 30 s timeout).
- Take the mutex (`exec 8>`, `flock 8`) before the loop: `test_other_calls_run_while_waiting` failed (error: the status call hit its 10 s timeout).
- Pass `--force` to the child: `test_times_out_on_a_live_holder_without_taking_it` failed.
- Disable the first-refusal stderr line: `test_acquires_once_the_holder_releases_mid_wait` failed.
- Send child stderr to /dev/null: `test_acquire_stderr_reaches_the_caller_on_success` failed.
- Accept a decimal timeout: `test_argument_errors_print_the_wait_usage` failed.
Not mutation-checked: the lease-lapse test's shared-clock case, the drive-owner test, per-row exit-code table rows, and the other assertions inside the tests above.

## Not expressible in this harness
- manage.md and docs/guide.md prose criteria (review reading, per ticket).
- `bash -n` / `shellcheck -S warning`: not run by me (lint is the implementer's/CI's); no lint run since no files were written.

## Failures
None.
