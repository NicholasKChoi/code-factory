# ENG-122 acceptance-test 7

Verdict: PASS. No tests written, no commit. Tip tested: cd22be8d415215c91c66d63e459b38d6a465b9fe.

## Coverage judgment
The diff's `tests/acceptance/test_drive_loop.py` already covers every behavioral criterion through the real boundary (drive-loop.sh run as a subprocess with a stub claude):
- detection table (10 cases): unfinished, foreground only, both notification forms, id matching, repeated notifications, post-result notification, subagent launch, malformed lines
- forced pick is not a skip
- cap stop
- failed-pass path unchanged (4 rows)

Nothing was left uncovered that is observable in this harness, so no tests were added.

## Run
- `python3 -m unittest discover -s tests/acceptance -p test_drive_loop.py`: 14 tests, OK (harness ran).
- Lint: `bash -n scripts/*.sh`, `py_compile tests/acceptance/*.py`, `shellcheck -S warning scripts/drive-loop.sh`: clean.

## Mutation checks (on scripts/drive-loop.sh, each undone with git checkout, `git diff --exit-code scripts` clean)
- Removed the `changed=yes` forcing line: 7 failures (every "unfinished" detection row with count, forced-pick test, cap test).
- Dropped the `$result == ok` condition: failed-pass rows "two error results in a row" and "error result then an ok pass" failed.
- Matched completion by count/position instead of tool_use_id: row "only the second of two launches completed" failed.

## Criteria not expressible
- Criterion 1 (manage.md wording) is by-reading only; wording is not tested per project rules.
- Real-stream shape was confirmed by the implementer, not re-verified here.
