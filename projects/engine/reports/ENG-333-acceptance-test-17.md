# ENG-333 acceptance-test 17

Delta since e60c851f: one commit, bb95bf0d, adds `DigestUrgentTest` to `tests/acceptance/test_drive_end_sweep.py`. I wrote no new tests and made no commit.

## Tests written
- None new. Reviewed the implementer's `DigestUrgentTest.test_a_cap_or_interrupted_end_posts_in_its_own_sweep_and_drops_its_held_pause_entry` (two rows, cap and interrupted). Each row holds a pause entry in the digest, runs a sweep, and asserts the urgent post is the only message and the pending file is empty.

## Results
- `python3 -m unittest discover -s tests/acceptance -p test_drive_end_sweep.py`: 41 tests, OK. The harness ran. `commands.acceptanceSetup` is empty.
- Skipped tests: none.
- `py_compile` on the spec file passes. The task checkout is clean, so lint has nothing to fix in my files.

## Mutation checks
Ran in the `mutate-ENG-333` scratch (`checkout.py scratch`, then removed). No provisioning was needed: the suite is stdlib Python. Each break was reset with `git checkout -- bot/run.py`, and `git diff --exit-code` was clean.
- `bot/run.py:546` `urgent` narrowed to `end.end == "interrupted"`, so a cap is no longer urgent. The cap row failed at the messages assertion (`[] != ['<@owner> **cap: drive stopped**...']`).
- `bot/run.py:546` `urgent` narrowed to `ended` with cls stop or cap, so an interrupted end is no longer urgent. The interrupted row failed at the messages assertion (`[] != ['<@owner> **interrupted: drive interrupted**']`).
- `bot/run.py:693` `digest.drop(path)` replaced with `pass`. Both rows failed at the pending-file assertion (the held entry is still in `logs` instead of `{}`).
- The test's name states no choice between alternatives, so no rejected-alternative break applies beyond the two `urgent` narrowings above.
- `tree-record.py` on the task checkout, before the scratch and after removing it: no status lines, hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f both times. The two match.

## Failures
None.

## Criteria not expressible
None.

## Verdict
verdict: PASS
tip: bb95bf0df0bf21fd3f6f0dd0cf16b5f2057d6350
