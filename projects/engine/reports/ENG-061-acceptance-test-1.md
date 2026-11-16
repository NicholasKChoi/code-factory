# ENG-061 acceptance-test 1: PASS

Tip 7286848, no new commits (no tests added; the implementer's tests cover every criterion).
`python3 -m unittest discover -s tests/acceptance`: 294 tests, OK (harness ran, 103s).
Diff touches only tests/acceptance/test_checks_evidence.py; scripts/checks-evidence.sh and commands/manage.md unchanged.

Criteria
- 1 (exit-0 anchored match, capture == head, both paths): assert_pin in test_decisions; mutation checks below.
- 2 (non-zero: no anchored match, contains `not qualified at <head>`; exit 3, ci-wait failure, exit 124 in test_7): covered.
- 3 pre-existing assertions kept: diff is 14 additions only.
- 4 acceptance passes: yes.

Mutation checks (all reverted; `git diff --exit-code scripts` clean)
- scripts/checks-evidence.sh:45 "qualified at"->"qualified on": test_decisions case 2 failed on assert_pin (match None).
- :58 same on checks-passed line: case 6 failed on assert_pin.
- :60 "not qualified"->"qualified" (ci-wait failure): case 3 failed (unexpected match).
- :59 same (exit 124): test_7 failed on assert_pin.
- :51 same (exit 3): cases 1 and 4 failed on assert_pin.
No failures, no spec-gaps. Nothing inexpressible.
