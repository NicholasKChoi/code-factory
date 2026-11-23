# ENG-148 acceptance-test 7

Verdict: PASS. Tip 1e93a39609bcb72d29056728a63c83de4f119ac7 (task checkout, no commit made).

## Tests written
None. The diff's LoopLockTest (tests/acceptance/test_drive_loop.py:434-458) already covers every
observable criterion: pass-row and discovery-row lingering process, flock taken non-blocking while
the process is alive (/proc stat not Z), and the prompts each row saw ([PASS, PASS], [DISCOVER, PASS]).
The header-text criterion is not testable per repo rules (no wording tests).

## Runs
- `python3 -m unittest discover -s tests/acceptance -p test_drive_loop.py`: 39 tests, OK (the touched
  component's existing specs plus LoopLockTest). Harness ran; acceptanceSetup is empty.
- `commands.lint`: rc 0 (shellcheck skipped if absent); working tree clean.

## Mutation checks
None run: I added no tests, rows, or assertions. The implementer's recorded breaks were not re-run by me.

## Failures
None.

## Criteria not expressible
Header sentence in drive-loop.sh (wording); verified by reading the diff: line 21 states every session
starts in run_claude without the loop's lock descriptor, and `9>&-` is on the claude call.
