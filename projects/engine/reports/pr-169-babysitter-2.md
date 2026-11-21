# PR #169 babysitter report 2

Verdict: RERAN

- PR: #169, eng-116-bug-tickets-link-docs (draft, open)
- Head SHA: d9cf381d61d477b5b80825da66f943907649b726 (matches expected)
- Run: https://github.com/NicholasKChoi/code-factory/actions/runs/44947476261
- Failed job: Unit tests (`python3 -m unittest discover -s bot/tests`), 28s
- Failing test: `test_discord.RequestLoopTest.test_a_request_that_vanishes_before_the_remove_starts_nothing`
  at `bot/tests/test_discord.py:596` in `tearDown`
- Signature: `OSError: [Errno 39] Directory not empty` from `shutil.rmtree`. A background task writes into the
  test dir while it is being removed. This is a race in the test, not an assertion failure.
- Classification: flake. The PR touches no file under `bot/` except `bot/tests/test_ticket_lint.py`, and the
  failing test is in `test_discord.py`, so the diff did not cause it.
- Action: `gh run rerun 44947476261 --failed` (exit 0)
- Rerun tally: unittest/test job 0 -> 1 (the tally key used by the caller is "test"; the failed job is named "Unit tests")

Not done: no code change, no push, no scratch checkout.

Note: the recent main CI runs show failures too (for example 5399bda and 9c8c67d). Those may be the same race
or something else; I did not investigate them.
