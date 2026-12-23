# Tech-lead report: batch ENG-289..ENG-293

## Decision

Stack check failed. I pushed nothing and opened or updated no PRs.

The brief has both members based on `main`: ENG-289 `eng-289-port-lock` (new) and ENG-293 `eng-293-port-discovery` (new). The graph agrees, since ENG-293 does not depend on ENG-289. But `eng-293-port-discovery` now sits on top of `eng-289-port-lock`: `git merge-base --is-ancestor eng-289-port-lock eng-293-port-discovery` exits 0. The batch simplify step did this (batch-ENG-289-ENG-293-simplify-1.md: "eng-293-port-discovery rebased onto eng-289-port-lock tip 5b88453 (fork point 5351180, 4 commits replayed)").

So ENG-293's diff against its intended base `origin/main` holds all 7 ENG-289 commits (9fbe8fcf..5b884535) besides its own 4 (d95dc035..fba62d17). A PR for it on `main` would carry the whole lock port. ENG-293 has to be linearized before any push. Two ways:
- Rebase `eng-293-port-discovery` back onto `main`: `git rebase --onto origin/main eng-289-port-lock eng-293-port-discovery`. The simplify report says the replay onto ENG-289 had no conflicts.
- Or record ENG-293 as stacked on ENG-289.

Engine follow-up, outside this batch: `agents/simplify.md` Trim step 2 rebases "the next member up onto this member's tip" for every batch. It does not check whether the upper member depends on the lower one. In a batch of two standalone members (both based on `baseBranch`), that stacks unrelated tasks, and this gate then fails the stack check. Evidence: `agents/simplify.md` lines 17 and 37 to 46, and the rebase line in batch-ENG-289-ENG-293-simplify-1.md. Either `gate.py`/`batch.py` should mark only dependent members for the rebase, or simplify should rebase only onto a member the upper one depends on.

## What I reviewed

- Bottom base: `5351180519d178bd78d64707de780835537982d9`, the merge-base with `origin/main`. `origin/main` itself is at 87df98d.
- Combined diff `5351180...fba62d17`: 42 files, +3605/-689.
- ENG-289 (`origin/main...eng-289-port-lock`): 33 files, +1223/-515. Hand-written logic: `scripts/lock.py` (430 lines, replacing `scripts/lock.sh`, 311 lines) and the caller call lines in `scripts/agent-phase.sh`, `scripts/upgrade-plan.sh`, `scripts/run-pass.py` (PORTED), `commands/manage.md`, `commands/managers.md`, `commands/upgrade.md`, `pipelines/milestone.md` and `references/manage/merge.md`.
- ENG-293 (its own commits, `eng-289-port-lock...eng-293-port-discovery`): 14 files, +2382/-174. Most of it is `tests/acceptance/models/discovery.json` (1777 lines) and the model test. Hand-written logic: `scripts/discovery.py` (213 lines, replacing `scripts/discovery.sh`, 146 lines) and the call lines in `scripts/drive-loop.sh` (the `plugin_files` list, the `due` call and its log line), `agents/discovery.md`, `pipelines/discovery.md` and `commands/manage.md`.

## Risk review: no blockers

- **ENG-289, `lock.py` against base `lock.sh`.** The mutex is still `<state>/manager.mutex`, taken with flock(2) (`lock.py:254-263`), so it excludes a still-running `lock.sh` caller. Everything else carries over unchanged:
  - The lock-file and yield-file names: the realpath SHA-1, and the empty-string hash for a path that cannot be resolved.
  - The JSON shape and summary lines.
  - The exit codes, including exit 1 for a non-integer lease inside the critical section.
  - The `--wait` attempt-per-subprocess rule. A signal during an attempt is deferred until that attempt returns, which is what bash does with a command substitution.
  - The yield cleanup on exit and on HUP, INT and TERM, the sleep cap, and the design-lane rules.

  Every caller (hook, bot, `drive-loop.sh`, `run-pass.py`, `control.py`, `design-ahead.py`, `drive-end.py`) resolves the script through `plugin.script_cmd`/`plugin.py exec`. The rest have their call lines moved to `python3 .../lock.py`, and the allow rules cover the `.py` form (`allow.py` header). No `lock.sh` call remains outside the frozen migrations and test stubs.
- **ENG-293, `discovery.py` against base `discovery.sh`.** The heredoc logic moved as is. The shell parts are reproduced:
  - The base-branch read: the first `baseBranch:` line, defaulting to `main`.
  - Exit 2 on an unreadable `REPO.md`.
  - Exit 1 with usage on a missing argument.
  - The fetch on `due` only, and the `origin/<base>`-then-`<base>` SHA lookup.
  - The passthrough of `code-repo.py` failures.
- **Invariants.** Neither member changes a REPO.md field, state file format or state dir layout. No step opens, undrafts or merges a PR. Commands and agents use only `${CLAUDE_PLUGIN_ROOT}` paths, and the rule statements that were renamed agree across files.
- **Open questions.** PROJECT.md has none.

## Merge risk and review focus (not opened; for when the stack is fixed)

ENG-289: **medium**, because it replaces `scripts/lock.sh`, a `criticalPaths` file, and its script CLI. It stays backward-compatible, and a revert undoes it.
- `scripts/lock.py:254-263` (`take_mutex`): if a different lock primitive were used, an old `lock.sh` caller and `lock.py` could both write the lock file, and two managers would run on one project. Pinned by `tests/acceptance/test_lock.py` `MixedMutexTest.test_lock_py_waits_while_the_old_lock_sh_is_inside_its_critical_section` and `test_lock_py_waits_while_a_direct_flock_holds_the_mutex`.
- `scripts/lock.py:162-202` (`Wait` signal handling and yield cleanup): if the yield request is left behind after a waiter is killed, the drive loop keeps stopping before its passes. Pinned by `tests/acceptance/test_lock.py` `test_yield_request_cleared_after_a_signal` (TERM, INT and HUP, checked with `yield_requested` and file absence), plus `test_yield_request_cleared_after_another_acquire_exit`.

ENG-293: **medium**, because it renames the discovery script CLI that the `drive-loop.sh`, `next.py` and prompt callers call. It is backward-compatible through the `.py` allow rules, and a revert undoes it. No hotspots: the heredoc moved as is, and `tests/acceptance/test_discovery_model.py` drives the archived `.sh` and the `.py` through the same total model.

There are no untested hotspots.

## Non-blocking notes

- `lock.py:406` resets SIGINT to its default outside `--wait`. That matches bash, which runs no trap before the first yield.
- I deleted the scratch checkout `worktrees/tech-lead-ENG-289-ENG-293` after writing this report.

## Verdict
verdict: NOT_LINEAR
