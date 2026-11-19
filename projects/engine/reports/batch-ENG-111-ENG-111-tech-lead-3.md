# Tech-lead: batch ENG-111-ENG-111

## Decision

PASS - stacked draft opened. No blockers, no untested hotspots.

## PRs (bottom to top)

- https://github.com/NicholasKChoi/code-factory/pull/164 - base `main` - new - head 19e70ccd888fc81438bd9cf1023b9de2207cd3b2

### Merge risk
**high** - changes which processes the cross-process board lock excludes (concurrency control on every QUESTIONS.md and BACKLOG.md write) and adds a raise-instead-of-write path on lock failure

### Review focus
- [`bot/board.py:276-292`](https://github.com/NicholasKChoi/code-factory/pull/164/files#diff-d7d2ef93a6420aec1e55223655a747773deee4942c558fb227c43d8417603730R276-R292) - if two writers resolve different lock paths (TMPDIR, `XDG_STATE_HOME` set for one and not the other) or the body runs when the lock open fails, a concurrent edit writes back a stale board and an owner answer is lost - check the path depends only on `XDG_STATE_HOME`/`HOME` and the realpath hash, and that an open or makedirs failure propagates before the body runs - pinned by [`bot/tests/test_lock_tmpdir.py`: test_answer_waits_for_and_survives_a_concurrent_edit_from_another_tmpdir](https://github.com/NicholasKChoi/code-factory/pull/164/files#diff-fc860f0982f9c2f4dbf6b7b337a7b05131dd33978ac164083b2ccb8c7d5695acR55-R95) and [`bot/tests/test_lock_tmpdir.py`: test_update_raises_and_leaves_the_board_unchanged_when_the_lock_cannot_be_taken](https://github.com/NicholasKChoi/code-factory/pull/164/files#diff-fc860f0982f9c2f4dbf6b7b337a7b05131dd33978ac164083b2ccb8c7d5695acR148-R166)

## What I reviewed

- Range `45576179d9e08788d1d48cd974a656be8fd7c521...19e70ccd888fc81438bd9cf1023b9de2207cd3b2` (6 commits) on `main`.
- 10 files, +230/-16 total; reviewable (non-test) +23/-11: `bot/board.py`, `bot/intake.py`, `CHANGELOG.md`. Tests: `bot/tests/test_lock_tmpdir.py` (new), `bot/tests/state_home.py` (new), XDG isolation in `test_board.py`, `test_discord.py`, `test_intake.py`, `test_sync.py`, and `tests/acceptance/test_control.py`.
- Invariants checked: No owner answer is lost (restored; lock failure raises before the body runs, no fallback), Merging stays gated (not touched), State upgrades (no REPO.md field / state format / state dir layout change; the per-user state dir is not the factory state dir). No open questions in PROJECT.md. `bot/sync.py` (criticalPath) is unchanged.
- Stack check: single task on `main`; no existing PR. Push was a new branch (no force). PR title set by `pr.sh create`; body set with `pr.sh body` (`body #164 rewritten`). No issue line: the ticket's Source is an RCA report, not a GitHub issue.

## Non-blocking notes

- Rollout window: until the bot is restarted after merge, the running bot keeps locking under `/tmp` while freshly pulled scripts lock in the state dir, so a non-sandboxed shell with TMPDIR unset loses the exclusion with the bot that it had before (sandboxed sessions were already split). The existing reconcile handoff asks for a bot restart when `bot/` changes; make sure that fires for this merge.
- `bot/run.py:36` `STATE_DIR` uses `os.environ.get("XDG_STATE_HOME", "~/.local/state")`, which treats an empty `XDG_STATE_HOME` differently from `board.state_dir` (pre-existing, outside the diff). Candidate BACKLOG item: have `run.py` use `board.state_dir`.
- `bot/board.py` still imports `tempfile`, which it needs for `mkstemp` in `update` (not dead).
- If `board.update` raises inside `sync.handle` (state dir unusable for the bot), the Discord answer gets no reply and is not recorded until a later replay. No production producer: the bot already writes its heartbeat in the same dir (`bot/run.py` `mkstemp(dir=intake.state_dir())`), so an unusable dir already breaks the bot.
