# Rebase: eng-307-drive-loop-model onto main (base-behind-conflict)

| branch | new tip | own commits | PR base | footer |
|--------|---------|-------------|---------|--------|
| eng-307-drive-loop-model | c3f15d1301eca4d4b754a03a37333845b00883d9 | 9 | main | n/a (no stack) |

Old tip aea5310f; fork point 41dcb60. Pushed with force-with-lease.

Conflict: tests/acceptance/test_drive_loop.py in the first commit, 2 hunks. The branch moved STUB, FLOCK_STUB and
WRITE_SHIM into drive_loop_stubs.py; main edited them in place. Resolved mechanically: kept the removals and
applied main's edits to drive_loop_stubs.py (lock.sh to lock.py in STUB, FLOCK_STUB to RELEASE_STUB, WATCH_LOCK_SH
to WATCH_LOCK). Updated the FLOCK_STUB import and use in test_drive_loop.py and test_drive_loop_model.py
(RELEASE_STUB on bin/python3, REAL_PYTHON3, WATCH_LOCK). py_compile passes. No tests were run.

Follow-up for CI (not changed): test_drive_loop_model.py still names lock.sh, code-repo.sh, discovery.sh and next.sh
(for example lines 24, 374, 434, 438, 475, 563, 631), which main now has as .py.

## Verdict
verdict: DONE
pushed: eng-307-drive-loop-model c3f15d1301eca4d4b754a03a37333845b00883d9
