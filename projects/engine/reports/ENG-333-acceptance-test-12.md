# ENG-333 acceptance-test 12

The spec file the diff adds (`tests/acceptance/test_drive_end_sweep.py`, 39 cases) already covers nearly every criterion. I added one test for the uncovered one.

## Tests written
- `DigestRepostTest.test_a_posted_digest_is_not_posted_again_on_later_sweeps`: after a digest posts, later sweeps (clock past the hold window) post nothing more, and the pending file is empty.

## Results
- `python3 -m unittest discover -s tests/acceptance -p test_drive_end_sweep.py`: 40 tests, OK (39 existing plus mine). `python3 -m unittest discover -s bot/tests`: 162 tests, OK. The harness ran. `commands.acceptanceSetup` is empty.
- Commit: e9b17ba07c2b6e22127d6f559669b899b8d370fb (test file only). `py_compile` passes on the file.
- Skipped tests: none.

## Mutation checks
Ran in the `mutate-ENG-333` scratch, created with `checkout.py scratch` and removed afterwards. The test file was copied in and committed there. No provisioning was needed: the suite is stdlib Python.
- `bot/run.py:786` `digest.remove(posted, now)` replaced with `pass`. The test failed at the `posts` assertion with `[2, 3, 4, 5] != [2]`. Reset with `git checkout`, and `git diff --exit-code` was clean.
- `bot/run.py:529` `self.save()` in `DriveDigest.remove` replaced with `pass`. The test failed at the pending-file assertion (`{...} != {}`). Reset and `git diff --exit-code` was clean.
- A restart assertion I first added could not fail on its own check (the earlier assertion fails first under either break), so I deleted it before the commit.
- The implementer's tests are unchanged and were not re-mutated here. Review 11 records the implementer's mutation checks.
- `tree-record.py` before the scratch: status `M  tests/acceptance/test_drive_end_sweep.py`, hash 22aba2cb…. After: same status, hash da1e2b98…. The hashes differ only because I edited my own test (deleted the restart assertion) after the first record and before the second. No other file changed.

## Failures
None.

## Criteria not expressible
None.

## Verdict
verdict: PASS
tip: e9b17ba07c2b6e22127d6f559669b899b8d370fb
