# ENG-170 implementer report

Status: needs_review
Branch: eng-170-acceptance-leaks-bot-wrappers, tip adfd4e84256f4b1f5c7c8d674d1d3e76024fe19f, base 0a46eb2
Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-170-acceptance-leaks-bot-wrappers

## Files
- tests/acceptance/test_question_bot_stale.py: BotCase records the wrapper pid from bot.pid when `start()` succeeds (skipped when no pid file, the systemctl-start test). `stop` runs `question-bot.sh stop`, then `os.killpg(SIGKILL)` on each recorded pid (ProcessLookupError tolerated), then asserts the bot lock is free (flock poll, 5 s).
- CHANGELOG.md: Unreleased bullet.

test_question_bot_pid.py needed no change.

## Tests
- All `tests/acceptance/test_question_bot_*.py` files: 45 tests OK. No `cf-acceptance` process or `flock -n 7` wrapper survived afterwards (pgrep).
- `python3 -m unittest discover -s bot/tests`: 113 OK (36 skipped, no discord.py). Full acceptance suite not run (acceptance-test's).
- Lint: `py_compile` of tests/acceptance/*.py and shellcheck ran clean; no script changed. Codegen and build are unset.
- The existing os.killpg cleanup in test_question_bot_only.py does not conflict: the only run finished OK, and the double kill is tolerated.

## Bug regression
The base has no lock assertion. Mutation M4 reproduces the base (the pid is not recorded, so only `stop` runs). Teardown of both `test_a_recorded_pid_that_is_not_the_bot_is_not_reported` and `test_a_missing_pid_file_is_not_reported` then fails with "the bot still holds its lock after teardown". Before the fix, running test_question_bot_pid.py alone left two wrappers (ticket's reproduction).

## Mutation checks
Run in the `mutate-ENG-170` scratch (removed). `tree-record.sh` on the task checkout before and after matched: ` M tests/acceptance/test_question_bot_stale.py`, hash 2d75c6d20eb49e548ab77fe55760c7c1f23dcb20. Provisioning: none was needed (stdlib only). Each break was run against test_question_bot_pid.py and reset with `git checkout --` plus `git diff --exit-code`.
- M1: `os.killpg(pid, SIGKILL)` replaced by `pass`. Both pid tests fail on the lock-free assertion.
- M2 (rejected alternative, signal the wrapper pid only): `os.kill(pid, SIGTERM)`. Both pid tests fail on the lock-free assertion, since the wrapper's TERM trap is deferred while its child runs.
- M3: assertion replaced by `assertTrue(True)`. Passes, as expected. This only shows the assertion is what M1, M2 and M4 fail on.
- M4 (base behavior): pid not recorded. Both pid tests fail on the lock-free assertion.
The mutation runs left leaked wrappers, because the tests I broke leaked them. I killed them by recorded pid.

## Doc claims
- CHANGELOG: "`BotCase` records the wrapper pid when `start` succeeds, and its teardown runs `question-bot.sh stop`, kills each recorded wrapper's process group, and fails the test when the bot lock is still held." The code is `BotCase.start` and `BotCase.stop` in test_question_bot_stale.py.

## Invariant check
No INVARIANTS entry touches tests/acceptance/**. Pre-existing assertions are unchanged, and no pre-existing test was edited.

## Unverified assumptions
None added.

## Out-of-scope findings
None.
