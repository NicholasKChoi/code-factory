# ENG-204 review 8

Branch eng-204-mutation-items-nested-repo-stderr, tip 0f90789b48f6261e1a4459c0a7e2dd3c726a5efe, base origin/main. Full review. Diff: `scripts/mutation-items.sh` (+4/-1), `tests/acceptance/test_mutation_items_stamp.py` (+41).

## Blocking findings

- scripts/mutation-items.sh:22 - contract (text) - The new header sentence says an untracked directory "still counts in `hash`". `state_hash` (line 223) hashes only paths for which `language()` is not None, so an untracked nested repo outside a test directory (for example a top-level `vendor/lib/`, listed as `vendor/lib/`, where `language()` returns None) never reaches the hash. The sentence says more than the code does, and a reader relying on it would expect a stale record when such a repo moves. Direction: replace header lines 21-22 (from "An untracked file") with the text below. Facts kept: an unreadable untracked file is named on stderr as skipped; an untracked directory is not; the examples (nested repo, directory symlink); the directory counts in `hash`, now with its condition.
  "# on stderr as skipped and the exit stays 0. An untracked file that cannot be read is named on stderr as
  # skipped too; an untracked directory (a nested repo, a directory symlink) is not, and counts in `hash`
  # when it is named like a test file or sits under a `tests/`, `test/`, or `__tests__/` directory."

## Acceptance criteria

1. Untracked nested repo under `tests/`: exit 0, no `unreadable` line, fails at base - pass. `test_untracked_nested_repo_is_quiet_and_follows_its_head` (:58) via `run_quiet` (:54-55); implementer's Bug regression record shows it failing at base 691e430 on `assertNotIn("unreadable", ...)` (:55) with `skipped tests/sub/: unreadable`.
2. Untracked directory symlink: exit 0, no `unreadable` line, hash changes on repoint - pass. Quiet and exit by `test_untracked_directory_symlink_is_quiet` (:68), also shown failing at base; repointing by the pre-existing `test_directory_symlink_under_a_test_dir_follows_its_target` (:42).
3. Unreadable untracked non-test file still named, exit 0, root-safe - pass. `test_unreadable_untracked_non_test_file_is_still_named` (:86) uses a dangling `notes.txt` symlink (fails to open as root too); the record's widened-skip break (`except OSError: pass`) fails :91. See note on "regular file".
4. Nested repo hash follows its HEAD; uninitialized submodule hash ignores outer commits - pass. :66 (break: `directory_state` returns "repo" without HEAD) and :84 (break: drop the realpath top-level check, the rejected alternative).
5. Uninitialized submodule dir: exit 0, no `unreadable` line - pass. :74 via `run_quiet`; unrecognized-kind line not asserted, as the criterion requires.
6. Pre-existing tests keep their assertions - pass. The diff only adds lines to the test file.
7. No INVARIANTS.md regressions - pass.

Code: the `os.path.isdir` skip (line 199) follows symlinks, so a directory symlink and a nested repo are skipped and a dangling symlink still reaches `open` and the `except OSError` line. `untracked` is unchanged, so `state_hash` sees the same paths as before and the `at` hash is unchanged for directories. Bug fix lands at the cause the ticket names (the untracked-file loop).

## Invariants touched

- Merging stays gated (Paths `scripts/**`): holds. No gh call added.
- Others: paths not touched.

spec-checklist: Contracts, Scope, Naming items hold (no Key surface names changed, nothing out of scope, no invented constants); the gh-call item holds; other engine items' paths are not touched.

## Mutation record

`mutation-items.sh <task checkout> origin/main` prints `at 0f90789b48f6261e1a4459c0a7e2dd3c726a5efe d0843eebadf40d5a`, equal to the hash in implementer report 7. Ten items printed (:54, :55, :58, :66, :68, :74, :84, :86, :90, :91); each has a row in report 7 whose failing line is the item's own (test items fail through their own `run_quiet` call or their own assertion). No earlier acceptance-test report exists.

## Lint

`commands.lint` (bash -n, py_compile, shellcheck -S warning): clean, exit 0.

## Bot reconciliation

REPO.md has no `reviewBot` block; skipped.

## Non-blocking notes

- tests/acceptance/test_mutation_items_stamp.py:52 - `run_quiet` is defined among the tests, while the file's other helpers (`stamp`, `write`, :13-24) sit above them; it also repeats `stamp`'s run and exit check rather than building on it.
- tests/acceptance/test_mutation_items_stamp.py:76 - `head = self.s.git("rev-parse", "HEAD")` is the same value as `base` on the line above; `base` could be used directly.
- Criterion 3 says "regular file"; the test uses a dangling symlink. That is the root-safe way the criterion allows, and the widened-skip break fails it, so I count it as a pass.
- The UI inspection did not run: no browser UI, and `commands.preview` is empty.
- I removed the review scratch before writing this report, which breaks the order common.md asks for. Nothing was lost; the report needs nothing from the scratch.

## Coverage

Reviewed: the full diff; `scripts/mutation-items.sh` header, `language`, the untracked loop, `directory_state`, `state_hash`, and the output loop; `tests/acceptance/test_mutation_items_stamp.py` in full; the `run`, `git`, and `commit` helpers in `tests/acceptance/fixture.py`; implementer report 7. REPO.md Review checklist: Every diff (no REPO.md field change, no plugin path references) and Scripts (header vs. exit codes holds; no git command added; no destructive step). Did not run the acceptance tests (the review gate does not run them).

## Required fixes

- [ ] scripts/mutation-items.sh:21 - (text) replace header lines 21-22 with:
  # on stderr as skipped and the exit stays 0. An untracked file that cannot be read is named on stderr as
  # skipped too; an untracked directory (a nested repo, a directory symlink) is not, and counts in `hash`
  # when it is named like a test file or sits under a `tests/`, `test/`, or `__tests__/` directory.

## Verdict
verdict: REQUEST_CHANGES
tip: 0f90789b48f6261e1a4459c0a7e2dd3c726a5efe
text-only: yes
