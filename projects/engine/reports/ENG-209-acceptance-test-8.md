# ENG-209 acceptance-test report

Branch `eng-209-handoff-delete-skips-answered`, base main, reviewed tip 446408c. Commit with my test: d1d4c2aac661f93a9990d6ef954c67871e548d73.

## Coverage judgment

The spec files the diff adds (`bot/tests/test_board.py`, `tests/acceptance/test_retro_gather.py` HandoffTest) already cover criteria 1 to 6: the guarded delete, the lock-ordering test, answered and clear, answer-arrives-late, answered and not clear, unanswered still deleted. I did not duplicate or rewrite them. Criterion 7 is docs, which the rules bar from testing.

## Tests written

- `bot/tests/test_board.py` `File.test_delete_rejects_a_missing_item_and_an_unknown_flag_with_exit_1_and_the_board_unchanged`: the CLI surface. `delete Q99 --unanswered` (missing item) and `delete Q6 --bogus` each exit 1, not the refusal code 3, and leave the board byte-identical. This pins that "answered" (3) stays distinct from failure (1) and that only the one flag is accepted.

## Results

- `python3 -m unittest test_board` (run in `bot/tests`): 35 tests, OK.
- `python3 -m unittest discover -s tests/acceptance -p test_retro_gather.py`: 45 tests, OK. This ran on the tree with my test added.
- Lint: `bash -n` and `py_compile` ran OK. shellcheck was not run; `commands.lint` skips it when absent.
- Skipped tests: none in the two runs I did. `commands.acceptanceSetup` is empty. I did not run the full acceptance suite or the discord-dependent tests.

## Mutation checks

All ran in the `mutate-ENG-209` scratch. It needs no provisioning (stdlib only, no `commands.codegen`). I ran each break through `run.sh`, reset it with `git checkout -- bot/board.py` plus `git diff --exit-code`, then removed the scratch.

- `bot/board.py:394`: accept any extra args by replacing `args[1:] in ([], ["--unanswered"])` with `True`. This is the realistic alternative of ignoring flag validation. It failed the "unknown flag" row: `AssertionError: 0 != 1`, because Q6 was deleted.
- `bot/board.py:409`: the `KeyError` handler returns 3 instead of 1. This is the alternative of treating any guarded failure as a refusal. It failed the "missing item, guarded" row: `3 != 1 : no such item: Q99`.
- I first drafted a "no id" row (`delete --unanswered`) and deleted it. `--unanswered` is then read as an id and fails with exit 1 as a missing item, so no realistic break fails the row.
- I made no new breaks for the implementer's existing tests; I added no rows to them and changed no assertions in them. The implementer's report records its own breaks.
- Tree record of the task checkout, before the scratch: ` M bot/tests/test_board.py`, hash f422b56d. After removing the scratch: ` M bot/tests/test_board.py`, hash 24d0e0e0. The hashes differ because I deleted the "no id" row from my uncommitted test between the two records, not because a break leaked. The scratch commits were never fetched back.

## Failures

None.

## Criteria not expressible

None.

## Verdict
verdict: PASS
tip: d1d4c2aac661f93a9990d6ef954c67871e548d73
