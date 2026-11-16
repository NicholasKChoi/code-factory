# ENG-046 acceptance-test 1

Verdict: PASS. Tip ddaf367f9951dc0df9069a3d399c86622e4fe318. No new commit; I wrote no tests.

The implementer's tests already cover every criterion that the harness can observe, so I added none.

## Harness run
`python3 -m unittest discover -s tests/acceptance -p test_checkout.py` ran in the task checkout: 154 tests, OK.
(`commands.acceptanceSetup` is empty.) I did not run the other acceptance files.

## Tests covering the criteria (all in `tests/acceptance/test_checkout.py`, `RepeatTest`)
- `test_local_rewrite_with_origin_unmoved_exits_4_naming_both_causes`: pins criterion 1. Exit 4, nothing moved, leading statement kept, and "did not move" plus both causes present.
- `test_repeat_call_after_a_stopped_call_fetched_the_move_exits_4_unreplayed`: pins criterion 2. Existing assertion kept, plus the added statement.
- `test_local_rewrite_with_origin_moved_by_this_call_omits_the_unmoved_statement`: pins criterion 4. Origin moved in this call and the branch was rewritten; "did not move" must be absent.
- Squash-merged-lower test and empty-`prev` test: pin criterion 3. Existing assertions kept, plus `assertNotIn("did not move")`.

## Mutation checks (both undone; `git diff --exit-code scripts` clean)
1. `scripts/checkout.sh` guard_replay: forced the `note` assignment unconditional (`[[ $prev != "$remote_sha" ]] ||` replaced by `false ||`). Only `test_local_rewrite_with_origin_moved_by_this_call_omits_the_unmoved_statement` failed, on `'did not move' unexpectedly found`.
2. `scripts/checkout.sh` guard_replay, the `die 4` at the rc==1 stop: dropped `$note`. Two tests failed, each on the assertion for the "this call's fetch did not move ..." text: `test_local_rewrite_with_origin_unmoved_exits_4_naming_both_causes` and `test_repeat_call_after_a_stopped_call_fetched_the_move_exits_4_unreplayed`.

Not mutation-checked: the `assertNotIn("did not move")` lines in the squash-merged-lower and empty-`prev` tests. Those stops die on paths that never read `note`, so no small break reaches them.

## Failures
None.

## Criteria not expressed in this harness
- `commands/manage.md` and `agents/` wording (criterion 6) is text, not observable through the script boundary. Review covers it.
- INVARIANTS regressions (criterion 7) is not a harness criterion.
