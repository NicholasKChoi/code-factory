# ENG-218 acceptance-test report

Branch eng-218-start-checks-bot-lock, tip b33d2dbf8f333695867978812b9c5b2384f55996. No commit made; the tip is unchanged.

## Tests written

None. The diff already adds `LostLockCase` in tests/acceptance/test_question_bot_stale.py. Its two tests cover every criterion observable at the boundary:
- A start that loses the lock exits non-zero, prints "another bot took the bot lock", and does not print `started`.
- `bot.pid` is the live holder's pid and `bot.signature` is the holder's. `bot.only` is absent, for both a plain start and `--only`.
- A later start with a different board still finds the holder through `stop` and prints `started`.

The uncontended-start criterion is covered by the existing `StaleBotCase`, `test_question_bot_pid` and `test_question_bot_only` cases, which ran and passed unchanged.

## Run

I ran `python3 -m unittest discover -s tests/acceptance -p 'test_question_bot_*.py' -v` through run.sh in the task checkout. `commands.acceptanceSetup` is empty. It ran 51 tests, all OK, in 98.7 s. The harness ran.

## Skipped tests

None.

## Mutation checks

None run. I added no tests, rows, claimed cases or assertions, so no unit of mine needs a break. I created no `mutate-<id>` scratch and ran no tree-record. The implementer's and review's mutation records cover the added spec.

## Failures

None.

## Criteria not expressible in this harness

None.

## Verdict

verdict: PASS
tip: b33d2dbf8f333695867978812b9c5b2384f55996
