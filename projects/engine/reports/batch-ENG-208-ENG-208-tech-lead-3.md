# Batch ENG-208-ENG-208 tech-lead

Decision: no blockers and no untested hotspots. I pushed the branch and opened a draft PR.

## Opened PRs (bottom to top)

- https://github.com/NicholasKChoi/code-factory/pull/287
  - base: `main`
  - new
  - head: 682fe0a16686788ecf7977b99b93e453edcde4f2

### Merge risk
**high** - new cross-process concurrency: the upgrade path now takes the bot's board lock and waits on it, and a new exit 1 stops the upgrade when the lock cannot be taken.

### Review focus
- [`migrations/015-board-followup.sh:50-77`](https://github.com/NicholasKChoi/code-factory/pull/287/files#diff-0344c4c7b5d8f9e3203e07a38562a125351ed54cabb4b7a20bb5bad52d01829b) (same shape in [`migrations/016-board-retro.sh:47-74`](https://github.com/NicholasKChoi/code-factory/pull/287/files#diff-4e9bd559ed5d9b6d64d2493d5b36a8897a41a3c1b384636380e7080d7391f93d)) - if the read moved outside the lock, or the `except OSError` grew to cover the read and replace, a bot answer written during the upgrade would be overwritten, or a failed write would be reported as a skipped board - check that the `try` wraps only `enter_context(board.locked(path))` and that the read, the shape-block check, and `os.replace` all run inside the `ExitStack` - pinned by [`tests/acceptance/board_migration.py`: test_waits_for_the_board_lock_and_keeps_an_answer_written_meanwhile, test_a_lock_that_cannot_be_taken_leaves_the_board_and_exits_non_zero](https://github.com/NicholasKChoi/code-factory/pull/287/files#diff-e483daebf9bc69c6cb30a8ea9d93eb2c158dec71fe5cd79c7bc7214a55a03b4f)

## What I reviewed

- Commit range `02c74de..682fe0a`, one commit. This is a standalone task on `main`.
- 6 files, +192/-53 in total. Reviewable logic is +78/-47: `migrations/015-board-followup.sh`, `migrations/016-board-retro.sh` and `commands/upgrade.md`. The rest is acceptance tests: `tests/acceptance/board_migration.py` and the two migration tests.
- Stack check: the diff holds only this task.
- `gh pr view` found no existing PR for the branch.
- The hotspot is pinned by assertions the tests make on the migration's behavior:
  - `board_migration.py:63,65,71`: the migration blocks while the lock is held, the board is unchanged while it waits, and an answer written meanwhile is kept.
  - `:82-88`: a lock that cannot be taken gives a non-zero exit and a byte-identical board, and a re-run applies the change.
  - Review recorded mutations that fail these assertions: a read before the lock, and a lock keyed by abspath instead of realpath.

## Invariants

- No owner answer is lost: strengthened.
- State upgrades are never skipped: no state format change, so no new migration is needed.
- Rules agree across agents: `commands/upgrade.md` is the only prose statement of the rule. The new exit 1 falls under its existing "any other nonzero exit stops the upgrade".
- Plugin paths stay portable: `upgrade.md` uses `${CLAUDE_PLUGIN_ROOT}`, and the migrations find `bot/` relative to `BASH_SOURCE`.
- Merging stays gated: not affected.

## Non-blocking notes

- `board.locked` waits on `flock` with no timeout. A process that held a board lock indefinitely would hang the upgrade. The bot holds the lock only for one write, so in practice this does not happen.
- The migrations now import `bot/board.py`. Its imports are stdlib-only, so this matches the stdlib-only decision for plugin scripts.

## Verdict
verdict: OPENED
pr: ENG-208 287 682fe0a16686788ecf7977b99b93e453edcde4f2 new
