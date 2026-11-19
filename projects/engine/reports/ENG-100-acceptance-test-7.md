# ENG-100 acceptance-test report 7

Verdict: PASS. No tests written; no commit made. Tip tested: a46bb91c55e07d15f87c452c57cf78a25d344a4d (task checkout eng-100-control-py).

## Runs
- `python3 -m unittest discover -s tests/acceptance` (commands.acceptance, full suite): 495 tests, OK (174 s). Includes tests/acceptance/test_control.py and the new allow.sh assertion in test_allow_coverage.py.
- `python3 -m unittest discover -s bot/tests` (commands.unit): 91 tests, OK, 21 skipped (discord.py not installed locally; the skip is the documented local behavior).
- Harness ran: yes (ScratchCase fixture, subprocess runs of control.py and lock.sh).

## Coverage judgement
tests/acceptance/test_control.py already covers every ticket criterion observable through the control.py boundary: refusal with no request written, non-refusing locks (none, lapsed, live drive, no kind), the bot-serves table for drive and file, symlink and trailing-slash path resolution, not-a-project-dir cases, usage errors with an untouched state dir, file bullet label, source default and driveOnAnswer branches, duplicate (both orders, other tag, extending text), concurrent filing deterministically held on board.locked, stdout cap for file and for a long phase, BACKLOG.md and request path as directories, repeat and symlink replacement, lock.sh status failure, and the QUESTIONS.md fallback split. Nothing was left uncovered, so I wrote no duplicate tests.

## Mutation checks
None required: I wrote no tests. I did not re-mutate the implementer's spec (the implementer's record is review's to check).

## Failures
None.

## Criteria not expressible
None. The deterministic held-lock intake test is in bot/tests/test_intake.py (unit suite, passes).
