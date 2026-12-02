# ENG-218 implementer report

- Ticket ENG-218, branch eng-218-start-checks-bot-lock, tip 6ce89d1791fdb3b7891c4a1b38e35e871d0b2b71
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-218-start-checks-bot-lock

## Files touched
- scripts/question-bot.sh: `start` passes the wrapper a handshake file (`TOOK`, a mktemp under the state dir). The wrapper writes `lost` or `held` after its `flock -n 7`. `start` waits up to 10 s for the file, and on anything but `held` prints "another bot took the bot lock ..." to stderr and exits 1. It writes bot.pid, bot.signature, and the --only record only after `held`.
- tests/acceptance/test_question_bot_stale.py: new `LostLockCase.test_start_that_lost_the_lock_fails_and_leaves_the_winners_records`. A `setsid` shim on PATH first runs a normal `question-bot.sh start` for another board, so the lock holder is a real bot. The shim then runs the real setsid.

## Tests
- `python3 -m unittest test_question_bot_stale` (run from tests/acceptance): 5 pass (4 existing, 1 new).
- The other test_question_bot_*.py files all pass: mode_migration 4, only 19, pid 3, service 16 (includes test_usage_is_the_whole_header_comment), service_edges 3.
- The header comment is untouched, since the "1 failure" exit code already covers the new exit. docs/guide.md has no claim that start always records the pid or reports success once a bot logs in, so it is unchanged.
- Invariants encoded:
  - A start that loses the lock exits non-zero and does not print `started`.
  - It leaves bot.pid as the live holder's pid.
  - A later start with a new board set finds the holder through `stop`.
  - An uncontended start still prints `started`.
- Acceptance spec: tests/acceptance/test_question_bot_stale.py, single-file command `python3 -m unittest test_question_bot_stale` (no acceptanceSetup set), result OK.

## Pre-existing tests edited
None.

## Doc claims
- New code comments: none. No docs changed.

## Pinned outputs
None.

## Bug regression at base
- Base SHA 24b6c971c2cab02af2e52db2140f7f52a41ac31b. I put the base `scripts/question-bot.sh` into the `mutate-218` scratch and ran `python3 -m unittest discover -s tests/acceptance -p test_question_bot_stale.py` there, rather than in a separate `regress-218` checkout.
- It failed at test_question_bot_stale.py:147 with `AssertionError: 0 == 0 : started (pid 52604), 1 board(s); ...`.

## Mutation checks
`mutation-items.sh` at final tip: `at 6ce89d1791fdb3b7891c4a1b38e35e871d0b2b71 30acb8a110fa6709`. Its items were built from this same hash.

I ran the checks in the `mutate-218` scratch. `tree-record.sh` of the task checkout before and after: empty status listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times. I made the scratch at `ba36b5c`, then copied in the final test file and committed it there. The scratch needed no dependency install and no codegen, since there is no codegen command.

| Item | Break (script line, change) | Alternative / base | Failing line |
|---|---|---|---|
| test def :138 | question-bot.sh handshake check `!= held` replaced by `false` | base behaviour (no check) | test_question_bot_stale.py:147 |
| :147 nonzero rc | same break | records written regardless, start succeeds | :147 |
| :148 no `started` | echo `started` added in the failure branch | rejected: print success then fail | :148 |
| :149 message | failure message text changed to `x` | n/a | :149 |
| :150 pid is the live holder | `echo "$wrapper" > "$pidfile"` inserted before the check (dead wrapper's pid recorded, exit 1 kept) | n/a | :150 |
| :154 later start rc 0 | `bot_pid` made to always return 1, so `stop` cannot find the holder | the downstream symptom | :154 |
| :155 `started` after the later start | uncontended success line `started (pid` changed to `running (pid` | n/a | :155 |

Other breaks that failed their own check and ended in teardown failures: break 1 and the dead-wrapper-pid break also failed `stop()` at line 63 because the leaked holder's lock was never freed. That is a teardown assert caused by the break itself.

## Codegen / build / lint
- codegen and build are unset.
- Lint: `bash -n`, `py_compile`, and `shellcheck -S warning` on scripts/*.sh and migrations/*.sh all pass.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`) not run: the change touches no bot/ code.

## Invariant check
Merging stays gated: no PR path touched. Existing assertions untouched.

## Unverified assumptions added
None beyond the ticket's. The test fakes the race with the setsid shim.

## Out-of-scope findings
None.

## Verdict
verdict: needs_review
tip: 6ce89d1791fdb3b7891c4a1b38e35e871d0b2b71
