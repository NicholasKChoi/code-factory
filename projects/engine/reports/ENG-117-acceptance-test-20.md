# ENG-117 acceptance-test report (20)

Verdict: PASS. One test written and committed. Tip tested: 45325cf; new commit 9ab65e1ac3bcc1edd6607b9d2bbc8d5f80c6cf77 on eng-117-lock-sh-wait.

## Coverage judgment
The implementer's LockWaitTest, LockExitCodeTest rows (test_lock.py) and YieldTest (test_drive_loop.py) cover every
test-expressible criterion, including the drive-loop yield stop, the queued `rerun` file surviving, the lapsed request,
and a live request at start. The one gap: `yield-requested`'s documented exit 2 (bad arguments, invalid
CODE_FACTORY_LOCK_LEASE) had no test.

## Test written
- `LockWaitTest.test_yield_check_rejects_bad_arguments_and_lease` (tests/acceptance/test_lock.py): rows no project, extra
  argument, lease 0, non-numeric lease each exit 2 with empty stdout and the named stderr fragment.

## Run
Harness ran: `python3 -m unittest discover -s tests/acceptance` (no setup configured): 551 tests, OK (208 s), including all
of test_lock.py and test_drive_loop.py. Lint commands (bash -n, py_compile) pass; shellcheck's availability not confirmed.

## Mutation checks (scripts/lock.sh, each undone with `git checkout -- scripts/lock.sh`; `git diff --exit-code scripts/` clean)
- `-ne 1` changed to `-lt 1` in the yield-requested arg check: row "extra argument" failed (0 != 2).
- `[[ 1 -ne 1 ]]` (arg check disabled): rows "no project" and "extra argument" failed.
- `lease=${CODE_FACTORY_LOCK_LEASE:-60}` instead of `positive_int`: rows "lease zero" and "lease not a number" failed.
- The stderr-fragment assertion was exercised by the rows above only through the exit code; not separately broken.
Earlier mutation checks on the implementer's tests are in report 11 and were not repeated.

## Not expressible in this harness
- manage.md and docs/guide.md prose criteria (review's reading).
- The bash 4 clock criterion (no bash 4 available to run it under).

## Failures
None.
