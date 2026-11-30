# ENG-191 acceptance-test report 11

Branch `eng-191-take-request-crash-keeps-request`, tested at `88f191b`; tests committed as `e7dd5592966d3c19eec44f433742cc17db898876`.

## Tests written

One new file, `tests/acceptance/test_take_request.py`. It runs `bot/run.py` `request_loop` in a subprocess, with a stand-in for the `discord` package so nothing is skipped. It uses the real `lock.sh` and `intake`, and a stub `drive-loop.sh` that records its arguments. The diff adds no acceptance spec, so nothing was excluded as already covered.

- `test_a_leftover_of_a_dead_bot_starts_one_drive_with_the_flags_its_content_calls_for` (rows full, lean): a dead-pid leftover starts one drive with the flags its content calls for, and no file remains after 3 sweeps.
- `test_a_bot_killed_mid_take_loses_nothing`: a real bot killed at the first open of the taken file leaves one taken file. A later sweep starts one lean drive and leaves no file.
- `test_a_leftover_of_a_running_process_is_left_alone` (rows: a running sibling, pid 1 which `os.kill` refuses with EPERM): the leftover is not started and stays byte-identical.
- `test_a_taken_file_not_named_for_a_pid_is_skipped_and_the_sweep_goes_on`: `request.abc.taken` is left in place and another project's request is still started.
- `test_a_leftover_and_a_newer_request_start_one_drive_and_the_full_one_wins` (rows: leftover full with newer lean, leftover lean with newer full, both lean): one drive, the right flags, no file left after 3 sweeps.
- `test_a_leftover_waits_while_the_request_must_wait_and_is_started_once_afterwards` (rows: interactive lock held via `lock.sh`, live yield file): nothing starts and the leftover survives byte-identical. After the hold ends, one drive starts.
- `test_a_leftover_of_a_project_the_bot_does_not_serve_is_left_in_place`.
- `test_two_bots_recovering_one_leftover_start_one_drive`: a second bot runs while the first holds the claim. One drive starts.
- `test_a_leftover_that_cannot_be_read_is_logged_and_the_sweep_takes_another_request`: the log carries an ERROR line, the leftover stays, and the other project starts.
- `test_a_request_that_cannot_be_read_stays_at_its_path_and_the_leftovers_are_still_taken`: this covers rework 1 and rework 2. The mode-0 request stays at its path with mode 0, and one lean drive starts.
- `DottedNameCase.test_a_request_loop_test_runs_by_dotted_name`: runs `python3 -m unittest test_discord.RequestLoopTest.<method>` as a subprocess. It uses a stand-in `discord` package so the class is not skipped, and asserts "Ran 1 test" with no skip.

## Results

- All 11 pass at the tip. The harness ran: `python3 -m unittest discover -s tests/acceptance -p test_take_request.py`.
- `bot/tests` unit suite, with discord.py on PYTHONPATH: 129 tests, OK.
- py_compile lint: OK. `shellcheck` was not run; I changed no shell scripts.
- Both permission-dependent tests assert their precondition first, so they fail loudly if run as root. Those are the mode-0 reads and the EPERM on pid 1.

## Mutation checks

The checks ran in the `mutate-ENG-191` scratch, created with `checkout.sh scratch` at `88f191b`, with my test file committed in it. The repo has no install step; `commands.codegen` and `acceptanceSetup` are empty, so I ran no provisioning commands. Each break was reset with `git checkout -- <file>` and `git diff --exit-code`. The scratch is removed.

All breaks are in `bot/run.py` except the last. Each failed on the assertion named.

| Item | Break (alternative substituted) | Failing assertion |
|---|---|---|
| dead-leftover test, both rows, plus the killed-mid-take and race tests | `take_request` `dead = []` (the base behavior: leftovers never read) | the starts list is `[]`; the race test's inner bot never runs mid-take, so the driver asserts and exits non-zero |
| lean row | `request_lean` always False | starts differ (no `--lean`) |
| full row, and the "both lean" row | `request_lean` always True | starts differ (`--lean` added) |
| running-process row (sibling) | `pid_running` returns `pid == os.getpid()` (only the bot's own pid counts as live) | a drive started for the leftover |
| pid 1 row (EPERM) | `except PermissionError: return False` | a drive started for pid 1's leftover |
| malformed name | a non-numeric pid part is appended to the dead list | starts include the `bad` project |
| leftover full, newer lean | `text = texts[0]` (first wins) | the start is lean |
| leftover lean, newer full | `text = texts[-1]` (last wins) | the start is lean |
| precedence rule | lean wins (`request_lean` selected first) | the start is lean |
| one drive | start a drive per text | two starts |
| wait, both rows | the `if wait: return` removed | a drive started |
| wait, interactive row | `kind == "interactive"` check made False | a drive started |
| wait, yield row | the yield-requested check made False | a drive started |
| leftover not deleted while waiting | leftovers removed when waiting | the file list is `[]`, not the leftover |
| unserved project | `served_projects` returns every sibling project dir | a drive started for the unserved project |
| two recoverers | `recover` reads the leftover in place, removes it, ignoring a missing file (the rejected alternative to rename-claim) | two starts |
| unreadable leftover, log | the `log.exception` removed | no ERROR line in stderr |
| unreadable leftover, sweep goes on | `recover` and `request_loop` catch only `KeyError` | exit code 1, not 0 |
| unreadable leftover stays | the put-back replaced by `os.remove(taken)` | the leftover file is gone |
| path request put back | the put-back removed in `take` | the file list is `[]`, not the request |
| mode preserved | `os.chmod(path, 0o644)` after the put-back | a drive started for the readable request (the mode-0 assertion is never reached) |
| path read error does not stop recovery | `return` instead of `texts = []` | no drive started |
| rework-1 order | leftovers removed before the path take | no drive started |
| killed mid-take, exit 9 | the taken name no longer ends `.taken` | exit 0, not 9 |
| killed mid-take, one file left | `os.remove(taken)` before the open | 0 files, not 1 |
| dotted name | `td:` `types.MethodType(...)` replaced by the plain function (the base) | non-zero exit with the `TypeError` |

Three results needed a change:
- The "this test process" row of the live-pid test could not fail. The bot is a different process, so a break on its own pid never reached it. I deleted the row.
- My first race hook ran the second bot before the open, so an in-place read could not be caught. I changed it to run after the open. The break then failed with two starts.
- The `os.rename` put-back alternative in `take` passes. It differs from `os.link` only when a request lands at the path during the read, which I cannot drive from outside the process. None of my assertions claims that case; the unit suite covers it.

Two assertions were dropped because no break could fail them: the exit-code checks in the dead-leftover and malformed-name tests.

Tree records of the task checkout:
- Before the scratch: `?? tests/acceptance/test_take_request.py`, hash `971732e88aa685fe71381f05305c2694f8a5f505`.
- After the commit: clean listing, hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`.
- The two differ only because I changed and then committed the test file. `6d9b3f2...` matches the clean hash the implementer recorded. The scratch is never fetched back.

## Failures

None.

## Not expressed in this harness

- A request that lands at the path while an unreadable one is being put back. The unit suite covers it.
- `take_request` when a leftover is named for the bot's own pid. The unit suite covers it.

## Verdict
verdict: PASS
tip: e7dd5592966d3c19eec44f433742cc17db898876
