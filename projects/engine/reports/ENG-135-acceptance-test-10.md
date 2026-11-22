# ENG-135 acceptance-test-10

Verdict: PASS. No tests written; no commit. Tip 1a6321d90733888b7f6f97099774d673f232f7b7 unchanged.

## Coverage
The implementer's spec files already cover every ticket criterion through the real boundary (next.sh and drive-loop.sh as subprocesses with a stubbed claude): `tests/acceptance/test_next.py` (env skip, no due check, lean drained conditions, untagged rule), `tests/acceptance/test_drive_loop.py` (DiscoveryTest, LeanLoopTest), `tests/acceptance/test_pass_context.py` (discovery rejected). I found no uncovered criterion worth a duplicate test, so I wrote none.

## Runs (harness ran, file by file under timeout, from tests/acceptance)
- test_next: 42 OK
- test_pass_context: 16 OK
- test_drive_loop: 38 OK
- test_discovery: 17 OK
- py_compile of the three edited test files: OK (the shellcheck part of lint is untouched, since no script was edited).

## Mutation spot checks of the implementer's tests
Run in scratch `mutate-ENG-135` (created with checkout.sh scratch, removed after; no provisioning commands needed, the harness is stdlib python). Each break was reset with `git checkout --` and `git diff --exit-code`.
1. `scripts/next.sh:71` `!= 1` to `== ""` (the rejected "any non-empty value" alternative): `test_drive_pass_env_skips_only_under_1` failed on rows value=0 plain and value=true lean.
2. `scripts/drive-loop.sh:382` dropped the `8>&-` close on the discover call: `test_discover_session_env_lock_owner_and_flock_window` failed on `dlock_fds` (1 != 0).
3. `scripts/drive-loop.sh:425` dropped `CODE_FACTORY_DRIVE_PASS=1` on the pre-pass next.sh: `test_bot_start_runs_discovery_once` and all three `test_discover_session_cap_and_extras` rows failed.
4. `scripts/drive-loop.sh:402` dropped `exec 8>&-` (flock held into passes): the flock-window test failed on `(dlock_free)` (False, False) != (False, True).

Task checkout before and after: status listing empty both times; tracked-diff hash e69de29bb2d1d6434b8b29ae775ad8c2e48c5391 both times, matching. I did not mutate every row or assertion of the implementer's tests, only these four breaks.

## Failures
None.

## Not expressible
None.
