# ENG-208 acceptance-test 5

Tip tested: 682fe0a16686788ecf7977b99b93e453edcde4f2 (no commit made by me).

## Tests written

None. The spec files the diff adds (`tests/acceptance/board_migration.py`, mixed into
`test_board_followup_migration.py` and `test_board_retro_migration.py`) already cover each
criterion observable through the migration boundary, for both 015 and 016:

- `test_waits_for_the_board_lock_and_keeps_an_answer_written_meanwhile` (criteria 1 and 3): the test holds
  `board.locked` on the real path, runs the migration through a symlinked state dir, asserts it blocks and
  leaves the board unchanged, writes an answer, releases, and asserts the answer survives with the field added.
- `test_a_lock_that_cannot_be_taken_leaves_the_board_and_exits_non_zero` (criterion 2): the board is
  byte-identical and the exit is non-zero when the lock fails, and a re-run applies the change.
- Pre-existing tests of both migrations are unchanged in assertion (criterion 4).
- Criterion 5 is review-checked; criterion 6 is not testable here.

## Run

`python3 -m unittest discover -v -s tests/acceptance -p 'test_board_*_migration.py'` via run.sh in the task
checkout: 14 tests, all OK, 0 skipped. (`commands.acceptanceSetup` is empty.)

## Mutation checks

Ran in the `mutate-ENG-208` scratch (created with `checkout.sh scratch`, no provisioning needed since the
repo has no install step). Each break was applied to both 015 and 016 and reset with `git checkout -- migrations`
plus `git diff --exit-code` before the next.

- `migrations/015-board-followup.sh:52`, `016-board-retro.sh:49` (`board.locked` call replaced by `pass`):
  the waits test failed with "TimeoutExpired not raised", and the lock-failure test failed on exit 0 == 0.
- Same lines, rejected alternative (own lock keyed by `abspath` instead of `board.locked`'s realpath key):
  the waits test failed with "TimeoutExpired not raised" (it holds the lock through a symlinked state dir).
- Read before taking the lock (pre-read of the board used under the lock): the waits test failed on the lost
  answer (`'Net.\n'` absent).
- `sys.exit(1 if unlocked else 0)` (015:77, 016:74) replaced by `sys.exit(0)`: the lock-failure test failed on
  the non-zero assertion.
- Proceed after an `OSError` (drop `continue`): the lock-failure test failed on the byte-identical assertion.
- The scratch was removed. `tree-record.sh` of the task checkout before and after: empty status listing both
  times, hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times, so they match.

## Failures

None. Criteria not expressible in this harness: criterion 5 (doc text), review-checked by design.

## Verdict
verdict: PASS
tip: 682fe0a16686788ecf7977b99b93e453edcde4f2
