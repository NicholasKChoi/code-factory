# ENG-204: Stop mutation-items.sh naming an untracked directory entry as unreadable

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: low
- **Risk**: standard
- **Invariants**: Merging stays gated
- **Unverified assumptions**: `git ls-files --others --exclude-standard` lists an untracked nested repo as one `dir/` entry with a trailing slash and an untracked directory symlink as one entry without it; `git rev-parse --show-toplevel` run inside an uninitialized submodule dir resolves to the outer repo
- **LOC estimate**: 10 (`scripts/mutation-items.sh` untracked-file loop, plus header wording; tests excluded)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG item "[follow-up ENG-192] `scripts/mutation-items.sh` `directory_state`: a nested repo dir under a test dir also prints a stderr line `skipped tests/sub/: unreadable`"

## Context

When an untracked nested repo (or a directory symlink) sits under a test directory, `mutation-items.sh` prints `skipped <path>: unreadable` on stderr, which reads like an error although the exit is 0 and the entry is correctly hashed as a directory. The branches of `directory_state` that handle a directory symlink, an initialized nested repo, and an uninitialized submodule have no test that pins their stderr; the initialized nested repo's HEAD in the hash is already pinned by `test_submodule_under_a_test_dir_is_hashed_by_its_head` in `tests/acceptance/test_mutation_items.py`.

### Cause

In `scripts/mutation-items.sh` the untracked-file loop (building `changes` from `git ls-files --others`) opens every entry as a file; a directory raises `IsADirectoryError`, an `OSError`, and the `except OSError` branch writes the "unreadable" line. It was reproduced read-only in a scratch repo: an untracked `tests/sub/` (a nested `git init`) and an untracked `tests/lnk` symlink to a directory each print the line, exit 0. The ENG-192 tests (`tests/acceptance/test_mutation_items_stamp.py`) assert only the hash and exit code, never stderr, so the noise went unseen. The same loop is the only place that reads untracked entries; `state_hash` already recognizes directories through `os.path.isdir`.

Docs: `docs/guide.md` GATES row (`mutation-items.sh`)

## Scope

- `scripts/mutation-items.sh`: in the untracked-file loop, an entry that is a directory (a nested repo, or a symlink resolving to a directory) is skipped without a stderr line. A file that cannot be read still prints `skipped <path>: unreadable` and the exit stays 0. A directory still contributes to the `at` hash exactly as before (`directory_state` unchanged in result). Update the header if its stderr or directory wording becomes untrue.
- No doc changes: the guide's GATES row says nothing about skipped or unreadable entries and stays true.
- `tests/acceptance/test_mutation_items_stamp.py` (or `test_mutation_items.py`, whichever the nearest siblings fit): add cases pinning stderr and hash for the three `directory_state` branches: an untracked initialized nested repo under a test directory, a directory symlink there (the existing symlink case asserts only the hash), and an uninitialized submodule dir there. Existing tests keep their assertions.

**Out of scope:** changing what `directory_state` hashes; the stderr line for an unrecognized test-file kind; reading nested repos' files as items.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] With an untracked nested repo under `tests/`, the script exits 0 and writes no `unreadable` line on stderr; a test fails at the base, where that line appears.
- [ ] With an untracked directory symlink under `tests/`, the script exits 0, writes no `unreadable` line, and the `at` hash changes when the link is repointed at a different path (respec 1).
- [ ] An untracked unreadable regular file that is not a recognized test file (for example `notes.txt` at the top level) still writes its `skipped <path>: unreadable` line and exits 0; a test fails if the skip is widened to every `OSError`. An unreadable test file keeps exiting 1 (`state_hash` cannot read it, as the header documents) and is out of scope. The test must make the read fail in a way that also works when the suite runs as root, or skip then. (respec 2)
- [ ] The hash for an initialized nested repo changes when that repo's HEAD moves, and the hash for an uninitialized submodule dir does not change when the outer repo commits; a test covers each case. The initialized-repo half already holds at the base, so its test is a pin, not a regression test.
- [ ] With an uninitialized submodule dir (a committed gitlink with an empty directory, which reaches the hash through the tracked-change path, not the untracked loop) the script exits 0 and writes no `unreadable` line; the `skipped <path>: unrecognized test file kind` line is out of scope and is not asserted either way. (respec 1)
- [ ] Pre-existing tests keep their assertions
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-29

- Underspecified: stderr expectation for the uninitialized submodule, the symlink hash wording, and a LOC estimate naming a doc edit Scope rules out.
- Changed: added the submodule criterion, reworded criterion 2 to repointing, dropped the guide from the LOC estimate, corrected the Context claim about existing tests.
- Branch work: none yet.

## Re-spec 2 - 2026-11-29

- Underspecified: criterion 3 did not name the file kind; an unreadable test file exits 1.
- Changed: criterion 3 names a non-test untracked file, puts the unreadable test file out of scope, and notes the root caveat.
- Branch work: none yet.

## Rework 1 - 2026-11-29 (review, text)

Source: reports/ENG-204-review-8.md; bounced tip: 0f90789b48f6261e1a4459c0a7e2dd3c726a5efe

### Findings

- scripts/mutation-items.sh:22 - the header sentence says an untracked directory "still counts in `hash`", but only test-like paths are hashed.

### Required fixes

- [ ] scripts/mutation-items.sh:21 - (text) replace header lines 21-22 with:
  # on stderr as skipped and the exit stays 0. An untracked file that cannot be read is named on stderr as
  # skipped too; an untracked directory (a nested repo, a directory symlink) is not, and counts in `hash`
  # when it is named like a test file or sits under a `tests/`, `test/`, or `__tests__/` directory.
