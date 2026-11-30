# ENG-204 acceptance-test report

Tip 432db2f0460dd03aaa8cdd0cff93ef57126d1e19 (unchanged; no tests added, nothing committed).

## Tests written

None. The implementer's cases in `tests/acceptance/test_mutation_items_stamp.py` already cover every
criterion through the script boundary, so adding more would duplicate them:

- nested repo quiet + hash follows HEAD (criteria 1, 4)
- directory symlink quiet (criterion 2), and repointing changes hash (existing test)
- uninitialized submodule dir: quiet, hash ignores outer commits (criteria 4, 5)
- unreadable untracked non-test file `notes.txt` (dangling symlink, works as root) still named, exit 0 (criterion 3)

## Run

Harness ran: `python3 -m unittest test_mutation_items_stamp test_mutation_items` in the task checkout:
23 tests, OK. No `acceptanceSetup` is configured.

## Mutation checks

Run in the `mutate-ENG-204` scratch (created with `checkout.sh scratch`, no provisioning needed: the
suite is stdlib Python). Each break was reset with `git checkout -- scripts/mutation-items.sh` and
`git diff --exit-code` returned 0.

- `scripts/mutation-items.sh:198` removed the isdir skip (the base behavior): `test_untracked_nested_repo_is_quiet_and_follows_its_head` and `test_untracked_directory_symlink_is_quiet` failed on `'unreadable' unexpectedly found`.
- `scripts/mutation-items.sh:205` widened the skip to every `OSError` (no stderr line): `test_unreadable_untracked_non_test_file_is_still_named` failed on `'skipped notes.txt: unreadable' not found`.
- `scripts/mutation-items.sh` `directory_state` dropped the realpath top-level check (the rejected alternative: an uninitialized submodule reads the outer HEAD): `test_uninitialized_submodule_dir_ignores_outer_commits` failed on hash `!=` after the outer commit.
- `directory_state` returns "directory" for an initialized repo: the nested repo test's `assertNotEqual` after HEAD moves failed.
- `directory_state` returns "directory" for a symlink: `test_directory_symlink_under_a_test_dir_follows_its_target` (existing, repoint) failed.
- `state_hash` directory branch writes an `unreadable` line: the submodule test's quiet assertion failed (also the symlink and nested repo quiet assertions).

No unmatched item. Scratch removed. `tree-record.sh` of the task checkout before and after: clean status,
hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times, matching.

## Failures

None.

## Not expressible

None.

## Verdict
verdict: PASS
tip: 432db2f0460dd03aaa8cdd0cff93ef57126d1e19
