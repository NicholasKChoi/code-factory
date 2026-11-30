# ENG-204 spec-gate report 6

ticket-lint: no errors or warnings. Base `origin/main`, read directly (no scratch checkout).

Report 4's gap (criterion 3 file kind) is closed: the criterion names a non-test untracked file (`notes.txt`) and puts the unreadable test file (exit 1) out of scope.

Checked against the base script:
- An untracked nested repo is listed by `ls-files --others` as `dir/`. The loop's `open()` raises `IsADirectoryError`, an `OSError`, so the stderr line appears. Criterion 1 fails at the base.
- A directory symlink under `tests/` has no extension, so `language()` returns `skip` and `state_hash` hashes it through `directory_state`. The repoint criterion holds.
- An unreadable top-level `notes.txt` prints the line and exits 0 (`language()` is None, so `state_hash` ignores it). Criterion 3 holds.
- A committed gitlink with an empty directory reaches the hash through `git diff --name-only`, and `directory_state` returns `directory`. Criterions 4 and 5 hold.
- `test_submodule_under_a_test_dir_is_hashed_by_its_head` exists, so the initialized-repo half is a pin, as the ticket says.
- The guide's GATES row says nothing about stderr or skipped entries, so "no doc changes" is right.

## Notes

- Context still has a `Docs: docs/guide.md GATES row` line, while Scope says no doc changes. Harmless; it could say "none needed".
- The header comment never mentions unreadable files, so it stays true. The "update if untrue" clause is harmless.

## Verdict
verdict: READY
