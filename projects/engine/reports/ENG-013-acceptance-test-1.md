# ENG-013 acceptance-test 1

Verdict: PASS. No tests written; the implementer's tests already cover the ticket. Tip tested: d0aeaf7 (no commit by me).

## Tests reviewed (tests/acceptance/test_drive_loop.py)
- test_cost_totals (CASES rows): `drive` now captures through a pipe with CAPTURE_TIMEOUT=10 s, under the 20 s renew interval. Covers both kill sites (EXIT trap rows: failed-pass, pass-cap; clean-exit rows: the rest).
- test_rerun_handoff_releases_output: flock stub queues the rerun marker after the last pass, so the clean-exit block execs a fresh loop. Asserts the "starting again" line, stub counter == 2, exit 0, bounded pipe capture. The minute-sensitive pass-line count from rework 1 is gone.
- Criterion on file redirect and workaround comment: gone from the file (diff checked).
- CHANGELOG line present (diff shows +1 line).

## Run
- `python3 -m unittest discover -s tests/acceptance`: 235 tests, OK (1 expected failure, pre-existing). test_drive_loop alone: 2 tests OK. Harness ran.
- Lint: py_compile on tests/acceptance/*.py OK; scripts changed only by one line, bash -n clean.

## Mutation checks (all undone, `git diff --exit-code` clean)
- scripts/drive-loop.sh:70 reverted to base (renewer keeps stdout/stderr): every CASES row fails with subprocess.TimeoutExpired after 10 s; handoff test fails the same way.
- scripts/drive-loop.sh:230 (`exec bash ...` replaced by `true`): handoff test fails (FileNotFoundError, because the last stdout line is the "starting again" text rather than a log path), not on the assertion that names the handoff. It fails for the right cause, but the failure message is indirect.

## Failures
None.

## Not expressible
None.
