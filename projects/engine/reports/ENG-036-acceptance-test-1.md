# ENG-036 acceptance-test 1

Verdict: PASS. Tip 2a035a78a084436ea73c712c38e0c2685e539ead. No commit made, no new tests written.

## Tests written
None. The implementer's tests in tests/acceptance/test_checkout.py already drive checkout.sh as a subprocess through the real boundary and cover every script criterion:
- replay onto an advanced origin (exit 0, `updated`, descendant of origin, push dry-run is a fast-forward)
- rewritten origin, only rework commits carried
- squash-merged lower branch (guard stop, nothing moved, cherry marks the lower commits `+`)
- no previous origin tip; repeat call after a stopped call
- failing guard reads (`merge-base --is-ancestor`, `rev-list`)
- conflicting replay aborted, with no rebase in progress, from a branch HEAD and a detached HEAD
- dirty tree and overwritten untracked file
- failing rebase and failing `rebase --abort`
- unchanged ff, reset and none paths (existing tests)

The doc criteria are prose, so they are not expressible in this harness.

## Run
`python3 -m unittest discover -s tests/acceptance -p test_checkout.py`: 152 tests, OK (the ResourceWarnings are pre-existing unclosed files). I did not run the full acceptance suite. Lint was not run because no files changed.

## Mutation checks
Each break was made in scripts/checkout.sh, the relevant tests rerun, and the break undone with `git checkout -- scripts/checkout.sh`. `git diff --exit-code` was clean after each.
- `guard_replay` `is_above` check (~line 415) made a no-op: `test_squash_merged_lower_commits_under_the_previous_origin_tip_exit_4_unreplayed` failed on `0 != 4` (replayed, exit 0).
- `guard_replay` no-prev and not-a-descendant `die 4` replaced with `return 0` (~lines 405-407): `test_no_previous_origin_tip_exits_4_unreplayed` and `test_repeat_call_after_a_stopped_call_fetched_the_move_exits_4_unreplayed` both failed on `0 != 4`.
- `undo_replay` `git rebase --abort` (~line 432) replaced with `true`: both conflicting-replay tests (the single-head one and the head-restore one) failed on the exit-code assertion (`1 != 4`, from the post-abort check in `undo_replay`), not on a setup error.
- Not mutated: the dirty-tree, untracked-file, failing-read and failing-step tests. They were already passing and were left unmutated; the guard reads are exercised by their own wrapper-fail tests.

## Failures
None.
