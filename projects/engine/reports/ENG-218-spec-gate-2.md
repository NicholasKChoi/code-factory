# ENG-218 spec gate 2

Read at origin/main. ticket-lint printed no errors or warnings.

Checked: `start`, `stop`, `running`, `bot_pid`, `await_login` and the wrapper's `flock -n 7 || exit 0` all exist in scripts/question-bot.sh as the Context describes. `bot.pid`, `bot.signature`, and `bot.only` are written right after the `setsid` spawn, as claimed. `BotCase` and its lock-free teardown assertion exist in tests/acceptance/test_question_bot_stale.py. No existing test_question_bot_*.py case races the lock between `stop` and the wrapper's take. Risk standard fits: no strongModelTriggers or criticalPaths hit that I found. Unverified assumptions and On merge are fine.

## Notes

- Criterion 3 is loosely worded ("once the lock holder is a bot recorded the normal way"). The implementer should make the lock holder a real bot or wrapper whose `bot.pid` and `bot.signature` were written by a normal `start`, so the later mismatched `start` reaches `stop` through `bot_pid`.
- `test_usage_is_the_whole_header_comment` (test_question_bot_service.py) ties the usage text to the header comment. Any header edit stays consistent with it, so add no lines to the usage block's range that the test does not expect.
- The header's exit-code line ("1 failure") already covers the new non-zero exit. docs/guide.md has no "start always records the pid" statement that I found; the conditional doc check in Scope is enough.

## Verdict
verdict: READY
