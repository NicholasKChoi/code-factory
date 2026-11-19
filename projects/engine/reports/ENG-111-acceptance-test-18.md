# ENG-111 acceptance-test 18

Tip dd94841d5ec6940978cf4008aab5bff14ed0f9d2. Result: PASS. No new tests written, no commit.

The diff's own tests (bot/tests/test_lock_tmpdir.py, the edited tests/acceptance/test_control.py) already cover every criterion through the real boundary (two real processes with different TMPDIR, `board.py answer`, `control.py file`). Nothing was left uncovered.

## Run (XDG_STATE_HOME set to a scratch dir)
- tests/acceptance discover: 518 tests, OK.
- bot/tests discover: 111 tests, OK (37 skipped, not related to this change).
- test_lock_tmpdir, test_board, test_intake: 47 tests, OK.
- `import intake, board` has no cycle.
- The scratch state dir was never created, so the runs wrote no lock files into the real state dir. Lock files already in ~/.local/state/code-factory are dated 23:26-23:27, before this run.

## Mutation checks (each undone with git checkout; `git diff --exit-code` clean)
- bot/board.py `locked` keyed under `tempfile.gettempdir()`: the two-TMPDIR test failed (the answer did not wait). The unset/empty-default, missing-dir/two-boards and cannot-lock tests also failed.
- `state_dir` default `~/.local/state` changed to `~/.cache`: both the unset and the empty subtests failed.
- `os.makedirs` removed: the unset and empty subtests and the missing-dir test errored.
- Lock key truncated to `[:0]` (all boards share one lock): the two-boards test failed.
- `state_dir` falls back to the temp dir on OSError: the "state dir under a regular file" subtest failed. The "lock file path is a directory" subtest did not fail in that mutation, because the lock open still raises there. It is not a gap: that subtest pins the open-failure path and is killed by the unlocked-body mutation below.
- `fcntl.flock` removed: the two-TMPDIR test and the two-boards test failed.
- Fallback to the temp dir, run against the acceptance test `test_unusable_state_dir_fails_filing_without_filing`: it failed (exit 4, not 1; the item was filed).
- Lock-open failure ignored and the body run unlocked, run against the same acceptance test: it failed the same way (exit 4, not 1).
- Not separately mutated: the "board file unchanged" assertion in the cannot-lock test. The fallback mutation breaks the same subtest, and `called == []` is checked before it.

## Failures
None.

## Not expressible
None. The ticket's unverified assumption (a sandboxed session can write the real ~/.local/state/code-factory) is not testable here because tests fake it with a temp XDG_STATE_HOME.
