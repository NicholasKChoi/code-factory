# ENG-149 spec gate (report 2)

**Verdict: READY**

ticket-lint printed no errors or warnings. I read `scripts/question-bot.sh` and the acceptance tests at `origin/main`. I ran no tests.

## Gaps

none

## Notes (non-blocking)

- The fake bot python in `BotCase` (`tests/acceptance/test_question_bot_stale.py`) only echoes "logged in" and sleeps, so it never sees its arguments. Criterion 1 ("the board list handed to the bot process") needs the new test to replace that fake with one that records `"$@"`, or to read `/proc/<pid>/cmdline`. The implementer can do this inside the new test file, so I did not mark it a gap.
- Where the service-installed refusal sits relative to `--respect-manual` on a manual project is not stated. `start --respect-manual --only <board>` for a manual project with the unit installed could skip with exit 0 or refuse with exit 1. Skipping first looks right, because a manual project starts nothing. A short row in the test is enough.
- Where the refusal sits relative to the `boards_list` settings check and the "already running with the same sig" early return is not stated. Criterion 6 holds either way. The simplest fit is to refuse in the `start)` case, right after option parsing.
- `docs/guide.md` has more to update than the two spots Scope names:
  - Around line 349-350, "`start <board>` without the option" means `--respect-manual`. Reword it so it does not read as `--only`.
  - Around line 373, the paragraph on how `start` restarts the service should say that `--only` is refused while the unit is installed.
  - The `run.py` table row near line 165 ("serves every registered board") is still true of `run.py`, so it needs no change.
- No other file mentions the behavior. `scripts/allow.sh` allows `question-bot.sh start *`, so `--only` calls match that rule without a change. `commands/drive.md`, `file.md`, and `manage.md` call `start` without `--only`.
- The invariant "No owner answer is lost" has `Paths: bot/**`. The ticket lists it as adjacent, which is fine.
