# ENG-111 implementer report 6

- Ticket: ENG-111 (Bug, high risk), key the board lock in the per-user state dir
- Branch: eng-111-board-lock-state-dir (base origin/main 45576179d9e08788d1d48cd974a656be8fd7c521)
- Tip: 0ad74ae39f5ad0905cb2d8310c47ac369b4b1ea3
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-111-board-lock-state-dir
- Own-commit check: skipped (the checkout did not exist before the call)

## Status: needs_spec

All of the work is done and committed, but one pre-existing acceptance test cannot pass under the
ticket's rule for existing tests ("Existing tests keep their assertions; only their XDG_STATE_HOME
setup changes"):

- `tests/acceptance/test_control.py:FileTest.test_unwritable_state_dir_exits_1_naming_the_step_after_filing`
  sets `XDG_STATE_HOME` under a regular file and asserts that `control.py file` (with `driveOnAnswer: true`)
  **still files the BACKLOG.md item**, then exits 1 with stderr naming `create state dir for drive request`.
  `intake.add` takes `board.locked` on BACKLOG.md. The ticket requires `locked` to raise when the state dir
  cannot be created, so filing now stops first: exit 1 with
  `control.py: append to BACKLOG.md: [Errno 20] Not a directory: ...`, and nothing is filed. No
  `XDG_STATE_HOME` setup can let the lock succeed while `intake.state_dir()` then fails, because both resolve
  and `makedirs` the same dir in one process. A re-spec has to decide this test's new assertions (for example:
  exit 1, `append to BACKLOG.md` in stderr, BACKLOG.md unchanged, no traceback). I changed none of its assertions.
  The branch's CHANGELOG entry already describes the new behavior. The earlier Unreleased entry for that
  `control.py file` step is now true only for `drive`, not for `file`.

Everything else in Scope and Acceptance is done. A re-spec can keep this branch as is.

## Files touched

- `bot/board.py`: new `state_dir()` (moved from intake). `locked` opens `board-<key>.lock` in `state_dir()`
  with no fallback. Module docstring updated, plus a docstring on `locked`.
- `bot/intake.py`: `state_dir()` now returns `board.state_dir()` (same docstring and behavior).
- `bot/tests/test_lock_tmpdir.py`: new. Two-process regression test, plus unit tests for the default dir,
  dir creation, a separate lock per board, and the failure path.
- `bot/tests/test_board.py`, `test_intake.py`, `test_sync.py`, `test_discord.py`: each adds a `setUpModule`
  that sets `XDG_STATE_HOME` to a temp dir and cleans it up after the module.
- `tests/acceptance/test_control.py`: `file_together` now patches `os.environ` `XDG_STATE_HOME` instead of
  `tempfile.tempdir`, and the unused `tempfile` import is removed.
- `CHANGELOG.md`: one Unreleased entry.

## Tests

- `python3 -m unittest discover -s bot/tests` (commands.unit): 111 run, OK, 37 skipped (discord.py is not
  installed locally, so the test_discord cases skip).
- `test_lock_tmpdir.py`, 4 tests. They encode:
  - One lock per board for every process of the user, whatever its TMPDIR.
  - The default dir is `~/.local/state/code-factory` when `XDG_STATE_HOME` is unset or empty.
  - A missing dir is created.
  - Different boards get different lock files.
  - A lock that cannot be taken means fn never runs and the board's bytes do not change. This guards
    "No owner answer is lost".
- Acceptance file I edited: `tests/acceptance/test_control.py`. Command, from the checkout:
  `timeout 300 python3 -m unittest discover -s tests/acceptance -p test_control.py`. Result: 37 run, 1 failure,
  the needs_spec test above. Before my edit to `file_together`, `test_concurrent_filings_each_land_once` and
  `test_concurrent_same_item_lands_once` also failed (`TimeoutExpired not raised`). After it, they pass.
  `commands.acceptanceSetup` is empty.
- Real state dir: after a full unit run, `~/.local/state/code-factory` holds no `board-*.lock` file. Only the
  pre-existing `bot-boards` is there.

## Pre-existing tests edited

All of these change only `XDG_STATE_HOME` setup, as the ticket's existing-test rule allows. No assertion changed.

- `bot/tests/test_board.py`: module-level `setUpModule`, covering every test.
- `bot/tests/test_intake.py`: module-level `setUpModule`, covering every test. `test_state_dir_follows_xdg_state_home_else_home`
  still patches its own env inside, and its assertions are unchanged.
- `bot/tests/test_sync.py`: module-level `setUpModule`.
- `bot/tests/test_discord.py`: module-level `setUpModule`.
- `tests/acceptance/test_control.py:FileTest.file_together` (used by `test_concurrent_filings_each_land_once`
  and `test_concurrent_same_item_lands_once`): the in-process lock follows the subprocess's `XDG_STATE_HOME`
  instead of its `TMPDIR`.

## Bug regression at base

- Base: 45576179d9e08788d1d48cd974a656be8fd7c521, in scratch checkout `regress-ENG-111`, since removed.
- Command: `cd bot/tests && timeout 120 python3 -m unittest test_lock_tmpdir`.
- `test_answer_waits_for_and_survives_a_concurrent_edit_from_another_tmpdir` failed with
  `AssertionError: TimeoutExpired not raised : answer took the lock while the other process held it`.
- The RCA copy (`reports/ENG-111-test_lock_tmpdir.py`, which has no wait assertion) was run at the same base
  to show the answer is lost. It failed with `'### Answer\nA' not found in ...` and the board showed
  `priority: high` but an empty Q1 answer.
- The other new tests also fail at base:
  - The default-dir and dir-created tests: FileNotFoundError, because no lock dir is made.
  - The failure-path rows: `OSError not raised`.

## Mutation checks

Each break was applied to `bot/board.py` by a script that restored the original file after every run. `git status`
was confirmed clean of board.py changes before the commit.

| Break | Test, row, or assertion that failed |
|---|---|
| M1 `locked`: lock dir = `tempfile.gettempdir()` | regression test: the wait assertion `TimeoutExpired not raised`. Also `test_control` `file_together` in both concurrency tests: `TimeoutExpired not raised` |
| M2 `state_dir`: default `~/.state` | default-dir test rows [unset] and [empty]: `assertTrue(os.path.isdir(want))` |
| M3 `state_dir`: `environ.get("XDG_STATE_HOME", default)` (empty counts as set) | row [empty]: `assertTrue(isdir)`. Row [unset] passes, as expected |
| M4 `locked`: file name `.lck` | `assertEqual(os.listdir(want), [lock_name])` in both default rows. The final listdir assertion in the dir-created test. Failure-path row [lock file path is a directory]: `OSError not raised` |
| M5 `state_dir`: drop `makedirs` | dir-created test: `locked` itself raises FileNotFoundError at the open, which is the behavior under test. No test assertion fires first |
| M6 `locked`: one key for all boards | `assertEqual(took, {"b": True})`, got `{}` |
| M7 `locked`: fall back to `gettempdir()` when `state_dir()` raises | failure-path row [state dir under a regular file]: `OSError not raised` |
| M8 `locked`: yield unlocked on OSError | both failure-path rows: `OSError not raised` |
| M9 `update`: fn runs before the lock | both failure-path rows: `assertEqual(called, [])` |
| M10 `update`: board written before the lock | both failure-path rows: byte-equality assertion |
| M11 `update`: skip write when fn returns None (holder edit lost) | regression test: `assertIn("priority: high")` |
| M12 `update`: skip write when fn returns a value (answer lost) | regression test: `assertIn("### Answer\nA")` |

All breaks were undone, and the tip contains none. During M3, a stray `bot/tests/code-factory/` dir was created
from an empty relative path. It was removed before the commit.

## Doc claims

- `bot/board.py` module docstring: "Every write holds a lock in the per-user state dir
  (${XDG_STATE_HOME:-~/.local/state}/code-factory, whatever TMPDIR is) and replaces the file atomically, so the
  bot and the manager's scripts never interleave. When the lock cannot be taken the write fails; it never runs
  unlocked."
  - Backed by `board.state_dir` and `board.locked`: no try/except and no TMPDIR read.
  - `board.update` writes only inside `with locked(path)`.
- `bot/board.py:locked` docstring: "Holds an exclusive lock on path, keyed in state_dir() so every process of the
  user takes the same lock whatever its TMPDIR. Raises OSError when the lock cannot be taken."
  - Backed by `locked`: `makedirs` and `open` propagate OSError. Tested by the failure-path rows.
- `bot/board.py:state_dir` docstring: copied unchanged from `intake.state_dir`.
- CHANGELOG entry:
  - Lock dir: `board.locked`.
  - QUESTIONS.md and BACKLOG.md: `board.update` and `intake.add`.
  - Raises and leaves the file unchanged: `board.update` and the failure-path test.
  - `control.py file` exits 1 at `append to BACKLOG.md` without filing: `control.py:file_item` catches OSError
    from `intake.add`. This was observed in the acceptance run's stderr.

## Codegen, build, lint

- codegen and build: not set in REPO.md.
- lint (commands.lint): OK, and shellcheck ran. `py_compile bot/tests/*.py`: OK.

## Invariant check

- No owner answer is lost: upheld and strengthened.
  - Writers with different TMPDIRs now exclude each other.
  - A lock failure aborts the write instead of splitting or skipping the lock.
  - `bot/sync.py` is unchanged.
- No other invariant applies to the paths touched.
- `intake.state_dir` behaves the same, and its existing test passes unchanged.
- `board` does not import `intake`, so there is no cycle.

## Unverified assumptions

None added. The ticket already lists the cross-process flock and a sandbox-writable state dir. Tests fake the
state dir with a temp `XDG_STATE_HOME`.

## Out-of-scope findings

- `CHANGELOG.md` Unreleased: the existing entry "`control.py file` with `driveOnAnswer: true` now exits 1 naming
  the step (`create state dir for drive request`) when the per-user state dir cannot be created" can no longer
  happen for `file`: filing fails earlier, at `append to BACKLOG.md`. The re-spec should decide whether that
  entry is narrowed to `drive`.
- Stale `code-factory-board-*.lock` files in `/tmp` and `/tmp/claude-1000` remain. Removing them is out of
  scope per the ticket.
