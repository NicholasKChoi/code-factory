# ENG-309 acceptance-test 11

Branch eng-309-port-drive-loop, input tip 3f9b87ac, output tip 1482da63f7fbe989ee8abf62ea766576555c4522.

## Tests written

The implementer's spec files already cover the ticket criteria: `test_drive_loop_model.py`, `test_drive_loop.py`, `test_drive_loop_port.py`, `test_drive_end.py` and the others. I added one test, in `tests/acceptance/test_drive_loop_port.py`.

- `LauncherSeamTest.test_the_launcher_patches_are_what_skip_the_usage_limit_wait` pins the "time and write seams" criterion. With the launcher patches on, the usage-limit wait is recorded (at least 3700 s) and the loop finishes. With `DRIVE_LOOP_LAUNCHER=off`, the loop really sleeps and the run times out. Without this test, nothing exercised the launcher's off switch.

## Run

- Whole acceptance suite on the input tip: `python3 scripts/test-parallel.py -j 8` gave 157/157 modules passed.
- `python3 -m unittest discover -s tests/acceptance -p 'test_drive_loop*.py'` ran 241 tests, all OK.
- The new test passes. `test_allow_coverage.py` and `test_load_budget.py` pass. `py_compile` passes on the new test file.
- Commits: d2dcd912 (the test) and 1482da63 (an assert that the recorded-wait file exists before it is read).
- Skipped tests: none seen.

## Mutation checks

The checks ran in the scratch `mutate-ENG-309` (`checkout.py scratch`), never in the task checkout. No provisioning commands were needed: the harness is stdlib-only and `commands.codegen` is empty.

- Before and after, `tree-record.py` on the task checkout printed an empty status listing and the content hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`. The two match.
- Break 1: `scripts/drive-loop.py:248`, `time.sleep(seconds)` in `pause` replaced with `pass`, so the loop never waits. The test failed at its own check: `assertTrue(os.path.exists(.../sleeps))`, "False is not true". The file was reset with `git checkout`, and `git diff --exit-code` was clean.
- Break 2: the same line, the sleep skipped only when the real builtin `time.sleep` is in place (`time.sleep.__module__ == "time"`). This is the rejected alternative: a loop that bypasses real waits. The recorded-wait assertion passed. The test failed at `assertRaises(TimeoutExpired)` with "TimeoutExpired not raised". The file was reset, and `git diff --exit-code` was clean.
- A first attempt, binding `time.sleep` at import, did not bypass the patch: the launcher patches before the script runs, so the test correctly still passed. It proved nothing and was not kept.
- The scratch was removed with `checkout.py remove`.

## Criteria not expressed

None.

## Verdict

verdict: PASS
tip: 1482da63f7fbe989ee8abf62ea766576555c4522
