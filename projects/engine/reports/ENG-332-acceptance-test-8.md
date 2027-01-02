# ENG-332 acceptance-test report 8

Tip: 54a546307276a4932c7cd11c2e51d79ab3199165 (no commit; I wrote no tests).

## Tests written

None. The implementer's spec files already cover every criterion observable through the boundary, so I added nothing:
- `bot/tests/test_board.py`: digest entry cap (6 accepted, 7 refused) and entry rejections; auto accept and reject cases; field render order.
- `tests/acceptance/test_board_digest_migration.py`: both-missing, one-present, no-thread, no-block, idempotent second run, items and `next:` unchanged with the same render, lock failure with the other boards still migrated (exit 1), usage (exit 2), template lines equal the migration's, `stateVersion` at least the migration's number.
- `tests/acceptance/test_answers.py`: adjusted for the new template lines.

## Run

The harness ran through run-command.py. Every test passed:
- `test_board_digest_migration.py`: 9 tests OK.
- `test_answers.py`: 14 tests OK.
- `bot/tests`: 165 tests OK.
- The `py_compile` and `migration-check.py` part of `commands.lint` exited 0.

I did not run the rest of the lint command or the full acceptance suite.

## Skipped tests

None seen in the runs above.

## Mutation checks (judging the existing specs)

All breaks ran in the `mutate-ENG-332` scratch. I made no other provisioning calls (`checkout.py scratch`, then `checkout.py remove`). Each break was reset with `git checkout -- <file>` followed by `git diff --exit-code`.
- `bot/board.py:141`, `check_digest` cap changed to `DIGEST_MAX + 1` (off by one). `test_digest_takes_one_to_six_entries...` failed on the seven-entry row with "ValueError not raised".
- `migrations/025-board-digest-fields.py:53`, insertion point forced to the block's end instead of before `thread:`. The lacking-both test, the one-field test (both subtests) and the lock test failed on their render-equality assertions.
- `bot/board.py:43`, `FIELD_ORDER` changed to put `thread` before `digest` and `auto`. `test_digest_and_auto_sit_after_criterion...` failed.
- `bot/board.py:156`, `valid_auto` reduced to the regex match with no real-date check, which is the realistic wrong implementation. `test_auto_takes_off_or_a_real_utc_minute` failed on `2027-02-30`, `2027-02-29`, hour 24, minute 60 and month 13.

`tree-record.py` output on the task checkout, before and after: empty status listing, hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times. The two match.

## Failures

None.

## Criteria not expressible

None.

## Verdict

verdict: PASS
tip: 54a546307276a4932c7cd11c2e51d79ab3199165
