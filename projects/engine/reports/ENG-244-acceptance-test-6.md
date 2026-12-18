# ENG-244 acceptance-test report

Branch eng-244-drive-end-lock-once, tip 20746cdb1ecdf8250fe44f8332e0cd2fa5aac65f. No commit made: I wrote no tests.

## Tests written

None. The diff already adds specs in `tests/acceptance/test_drive_end.py` and `tests/acceptance/test_drive_end_sweep.py`. Together they cover every criterion observable through the boundary, so I added nothing:

- Hung `lock.sh` exits 1 with a `drive-end.py:` message and no `end` value: `EndTest.test_a_lock_call_that_does_not_return_in_time_is_an_error_never_interrupted`.
- Several old logs of one project cause one `lock.sh status` call per sweep, and none when no log needs it: `LockReadTest.test_one_sweep_reads_the_lock_once...` and `test_a_sweep_where_no_log_needs_the_lock_never_reads_it`.
- A failed read posts nothing and records nothing: `LockReadTest.test_a_failed_read_fails_every_log_that_needed_it_and_posts_nothing`.
- A lock released between sweeps is read again: `LockReadTest.test_a_lock_released_between_sweeps_is_read_again`.
- Footer reads the lock once per project: `FooterTest.test_a_stopped_newest_log_reads_the_projects_lock_once`.
- The reader's contract: `LockReaderTest` (two tests). Criterion 6 (unchanged behavior) is covered by the unchanged existing tests.

## Run

Each file ran through `run.sh` with `python3 -m unittest discover -s tests/acceptance -p <file>`. `commands.acceptanceSetup` is empty.

| File | Tests | Result |
|------|-------|--------|
| `test_drive_end.py` | 45 | OK |
| `test_drive_end_sweep.py` | 23 | OK |
| `test_lock.py` (touched component) | 36 | OK |

Skipped tests: none.

## Mutation checks

The checks ran in the `mutate-ENG-244` scratch, created from the task branch with `checkout.sh scratch`. The scratch needed no provisioning (stdlib Python, no codegen). Each break was made in the scratch, run, and reset with `git checkout -- <file>`. `git diff --exit-code` returned 0 after each reset. `tree-record.sh` of the task checkout (empty status listing, hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`) was identical before the scratch was created and after it was removed.

| Break | Result |
|-------|--------|
| `scripts/drive-end.py` `live_locks`: drop `timeout=LOCK_TIMEOUT` | The hung-lock test failed on `assertLess(elapsed, 20)`, with 29.2 s observed. |
| `scripts/drive-end.py` `LockReader.__call__`: `if True:`, so no cache | `LockReaderTest` failed on `2 != 1` and `3 != 1`. The footer once-per-project test also failed. |
| `scripts/drive-end.py` `LockReader.__call__`: cache a failure as `([], None)`, a no-live-locks result | The sweep test `test_a_failed_read_fails_every_log...` failed because an interrupted post appeared where `[]` was expected. `LockReaderTest` and the footer failing-lock test also failed. |
| `scripts/drive-end.py` `drive_stopped`: second read through `live_locks(project)` instead of the reader | `FooterTest.test_a_stopped_newest_log_reads_the_projects_lock_once` failed on the call list, which gained extra calls. |
| `bot/run.py` `drive_end_sweep`: new `LockReader` per log (the per-log alternative) | The sweep tests failed on `10 != 4` and `2 != 1`. |
| `bot/run.py` `drive_end_sweep`: stop passing `locks` to `summarize` | The same two sweep tests failed. |
| `bot/run.py`: reader kept per project across sweeps (a module-level cache) | `test_a_lock_released_between_sweeps_is_read_again` failed on `0 != 1`. The once-per-sweep count test and a `PostTest` also failed. |

Each failure was on the item's own assertion. No item went unmatched.

## Criteria not expressible

None.

## Verdict
verdict: PASS
tip: 20746cdb1ecdf8250fe44f8332e0cd2fa5aac65f
