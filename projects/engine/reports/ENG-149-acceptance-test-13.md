# ENG-149 acceptance-test 13

Verdict: PASS. Tip tested 807c354, new commit f2a5e4d91497c1471b5081ff2678acb01c50596f on eng-149-question-bot-only-one-board.

## Tests written
- `tests/acceptance/test_question_bot_only.py::OnlyRun::test_install_service_stops_the_only_bot`: pins "install-service stops an --only bot" (the one rule in the ticket's "what ends an --only run" list the existing spec left uncovered).

The existing spec already covers the other criteria that can be observed through the boundary. Docs and prompt wording criteria are not tested (CLAUDE.md forbids wording tests). The Usage-equals-header check is the existing Usage test.

## Results
- `python3 -m unittest discover -s tests/acceptance -p 'test_question_bot*.py'` in the task checkout: 45 tests, OK (44 before the new test, also OK at 807c354).
- Lint: `bash -n scripts/*.sh` and `py_compile tests/acceptance/*.py` passed. I did not run shellcheck, and no script changed.

## Mutation checks
Run in scratch `mutate-eng-149`, which held the tip plus the test file. The scratch was removed afterwards.
- `scripts/question-bot.sh` `install_service`, `stop || exit 1` replaced by `:`. `test_install_service_stops_the_only_bot` failed at `assertFalse(self.bot_running())` ("True is not false"). Reset with `git checkout`, and `git diff --exit-code` was clean. The sed also touched a second `stop || exit 1` line, but the failure was on the test's own assertion.
- `install_service`, `systemctl --user restart "$unit"` replaced by `:`. The test failed at `assertEqual(done.returncode, 0)` (the bot never logged in). Reset and clean.
- I wrote an extra `assertIn("restart", stub_calls)` and an `assertTrue(bot_running())` precondition. Neither could fail before an earlier assertion in the same test did, so I deleted both.
- Both breaks fail on the test's own checks. No alternative-choice mutation applies, because the test names no choice.
- `tree-record.sh` on the task checkout before the scratch:
  ` M tests/acceptance/test_question_bot_only.py`, hash 8b3c2834399e5f6df8c1b31cb48c138fd6fcd835.
  After removing the scratch: same listing, hash 210d2a8bffdbd4525c606a3ef549b306d9ca1428. The hash differs because I deleted the two redundant assertions from the test file in the task checkout after the first record. Those are the only edits since. No production file in the task checkout was touched.
- Provisioning in the scratch: none needed (`commands.acceptanceSetup` is empty; the harness builds its own fixtures).

## Failures
None.

## Not expressible
None, apart from the docs and prompt-wording criteria, which are deliberately not tested.
