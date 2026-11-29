# ENG-155 acceptance-test report 15

Tip after my work: 785b80ad0c2ea3b9fa5227098da07b4007c1d898 (branch eng-155-manage-driver-handoff-and-guide, was b1932ba).

## Tests written

- `tests/acceptance/test_allow.py` `DriverHandoffAllowTest.test_plain_allow_adds_the_driver_handoff_rule`: `scripts/allow.sh` with no flag writes the `Bash(python3 <plugin>/scripts/driver-handoff.py *)` rule (criterion 7, the allow.sh half). It follows `RunPassAllowTest`.

The implementer's `tests/acceptance/test_driver_handoff.py` already covers `list`, `done`, `route`, the usage exits, the empty-field rule, the reused key, the failed rewrite, and rerun safety. I did not duplicate or edit it. The manage.md, guide.md, init.md, and upgrade.md criteria are prose that CLAUDE.md forbids testing, so I did not express them in this harness. `test_allow_coverage.py` already scans manage.md's new calls.

## Run

- `test_driver_handoff`, `test_allow`, and `test_allow_coverage`: 41 tests, all OK.
- The whole `commands.acceptance` discover run hit my 500 s timeout and was killed with exit 143. I did not see it finish, so I make no whole-suite pass claim. The three touched files ran separately and passed.
- The harness ran. `commands.lint` printed no errors. `commands.acceptanceSetup` is empty.

## Mutation checks

All ran in scratch `mutate-ENG-155`, created with `checkout.sh scratch`. The scratch needed no provisioning, since the harness is stdlib Python and `acceptanceSetup` is empty. I committed my test file there with an explicit path.

- Break: deleted the driver-handoff rule line from `scripts/allow.sh:79`. Run against `DriverHandoffAllowTest.test_plain_allow_adds_the_driver_handoff_rule`. It failed on its own `assertIn` ("Bash(python3 .../scripts/driver-handoff.py *)" not found in the allow output). I reset the file with `git checkout -- scripts/allow.sh`, and `git diff --exit-code` was clean.
- The test names no choice between alternatives, so I substituted no alternative implementation.
- I removed the scratch with `checkout.sh remove`.
- `tree-record.sh` on the task checkout, before and after the scratch work, gave the same output: ` M tests/acceptance/test_allow.py`, hash 711304a90284115c098720652142ef10ccf5f18f. This was taken before my commit.

## Failures

None.

## Verdict
verdict: PASS
tip: 785b80ad0c2ea3b9fa5227098da07b4007c1d898
