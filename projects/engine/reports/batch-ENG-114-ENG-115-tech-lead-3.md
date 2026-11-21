# Tech-lead: batch ENG-114-ENG-115

Decision: OPENED (no blockers, no untested hotspots). Two standalone draft PRs, each based on main.

## PRs
- ENG-114: https://github.com/NicholasKChoi/code-factory/pull/167, base main, new, pushed 67fcc19e3eb43a5ef5c669f5b6da2e4b6e207c1c

  ## Merge risk
  **low** - a one-expression change to the bot's state-dir default, revertible, no public surface or critical-path symbol, and the new test pins set, empty, and unset.

  ## Review focus
  No hotspots: one expression changes (`get(..., default)` to `get(...) or default`), and the new test checks all three env states against `intake.state_dir` in a subprocess that imports `run.py`.

- ENG-115: https://github.com/NicholasKChoi/code-factory/pull/168, base main, new, pushed 852e30ffb5ef3348160a8a832e3ee53de043a498

  ## Merge risk
  **medium** - it changes the error output of the `board.py` CLI that scripts and agents call; it stays backward-compatible (same exit 1, nothing on stdout) and a revert undoes it.

  ## Review focus
  No hotspots: one `except OSError` clause after the existing `KeyError` and `ValueError` handlers, and the new tests pin the one-line message, exit 1, empty stdout, and an unchanged board for every write command and each read command.

## Reviewed
- ENG-114: origin/main...67fcc19 (2 commits): bot/run.py (+1/-1), bot/tests/test_run_state.py (+45), CHANGELOG.md (+5).
- ENG-115: origin/main...852e30f (1 commit): bot/board.py (+3), bot/tests/test_board.py (+30/-2), CHANGELOG.md (+3).
- Checked against INVARIANTS.md (bot/** "No owner answer is lost", "Merging stays gated"), criticalPaths (neither touches bot/sync.py, lock.sh, checkout.sh), PROJECT.md Open questions (none).
- Stack check: each branch's diff against main holds only its own task. Neither branch had an open PR.

## Non-blocking notes
- ENG-114: a bot that ran with an empty XDG_STATE_HOME before this change kept its thread files in a relative `./code-factory` dir; after upgrade it reads `~/.local/state/code-factory` and starts without that thread map. No producer of an empty XDG_STATE_HOME in production was found in the repo (no service unit or script sets it empty), so this is a note only.
- ENG-115: in `add`, an OSError on the re-read after a successful `update` now prints `add failed: ...` and no id although the item was written. The pre-change behavior was a traceback with the same exit 1, so this is not new.
- Both CHANGELOG entries insert at the top of `## Unreleased`; whichever merges second needs a trivial rebase.
