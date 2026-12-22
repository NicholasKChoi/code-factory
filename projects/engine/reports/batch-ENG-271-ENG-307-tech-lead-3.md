# Tech-lead gate: batch ENG-271-ENG-307

## Decision

No blockers and no untested hotspots, so I opened eight draft PRs. Every member is standalone on `main` and has no dependency branch. Every member was new: before the push, no branch had an open PR or a remote branch.

## Opened PRs (bottom to top)

### ENG-271 - https://github.com/NicholasKChoi/code-factory/pull/364 - base main - new - head ca6d284ce1985ae3c63510986294ee96ee3f6dfb

## Merge risk
**medium** - renames the CLI that prompts and the drive loop call for three plugin scripts (public surface); the behavior is pinned by both-impl model tests and a revert undoes it

## Review focus
No hotspots: each port is a line-for-line translation whose every exit and output line is pinned by a model transition run against both the old `.sh` and the new `.py`, and the drive loop already builds its guard hook commands through the resolver, so the guard switch needs no loop change.

### ENG-272 - https://github.com/NicholasKChoi/code-factory/pull/365 - base main - new - head 449a2a33cbc62b236889d485d0de53867c9d6f2d

## Merge risk
**medium** - renames the CLI of the first plugin call every manager pass makes (public surface); backward-compatible behavior, and a revert undoes it

## Review focus
No hotspots: the script is 40 lines of parsing whose every output line and exit is pinned by model transitions run against both impls, and `test_state_version.py` builds its migrations dirs per case so a new migration cannot mask a regression.

### ENG-273 - https://github.com/NicholasKChoi/code-factory/pull/366 - base main - new - head 16ff92f00cce9fd7ebb76730f0530a88e18023b7

## Merge risk
**medium** - `checkout.sh` `read_rows`, a critical path that decides which checkouts `clean` keeps, now reads rows through `graph.py`, and the graph CLI that every prompt calls is renamed; behavior is the same and a revert undoes it

## Review focus
- [`scripts/checkout.sh:784`](https://github.com/NicholasKChoi/code-factory/pull/366/files#diff-9a1f27ce003993721c6eeb3f2cdbe635c853ad9a92edba83ffc896f949f164fbR784-R784) - if `graph.py list branch status` printed a row differently from the shell script, `checkout.sh clean` would treat a live task checkout as retired and delete it - check the call still fails closed (`|| die 1`) and its output feeds the same parse - pinned by [`tests/acceptance/test_checkout.py`: test_branch_on_retired_or_archived_rows_is_removed_and_another_projects_live_row_keeps_it, test_unreadable_graph_exits_1_before_removing_anything](https://github.com/NicholasKChoi/code-factory/pull/366/files#diff-6173be227183c758ee387210a8651b2b8d9cd819b81c9d257fa048a88316099aR1911-R1944)
- [`scripts/graph.py:176-217`](https://github.com/NicholasKChoi/code-factory/pull/366/files#diff-3fc56e1699df43c2b086562b3ab657679ad18b9fb8780614a3aece5b2043f1f7R176-R217) - a wrong row index in `archive` or `add` would drop or misplace a row of the live graph, losing a task's state - check the dependsOn refusal and the insert position after the last row - pinned by [`tests/acceptance/test_graph_model.py`: the archive and add transitions, whose state predicates compare the whole graph and ARCHIVE.md bytes, both impls](https://github.com/NicholasKChoi/code-factory/pull/366/files#diff-60ee70bfed560b7eda6e9067bf9826d3189bd898340b4389f11ccf21c8ea822eR57-R126)

### ENG-274 - https://github.com/NicholasKChoi/code-factory/pull/367 - base main - new - head a9c25b609747b31fb0548924447a1386bc887e6e

## Merge risk
**medium** - renames the CLI whose output decides which checks the auto-merge path waits for (public surface); same parser, and a revert undoes it

## Review focus
No hotspots: the parser body is moved unchanged from the heredoc, only the usage check is new code, and `test_required_checks.py`, the model, and the new `ci-wait` and `checks-evidence` cases pin exit 5 reaching both callers.

### ENG-277 - https://github.com/NicholasKChoi/code-factory/pull/368 - base main - new - head 136b90994a460aacb7f97c64814531a1ea6f553d

## Merge risk
**medium** - renames the CLI that `merge.sh` calls before every squash or merge auto-merge (public surface); same output, and a revert undoes it

## Review focus
No hotspots: the body-building code is the shell script's Python moved into `build()` unchanged, and the shell around it (argument checks, gh read, counter call, write and cleanup on a failed write) is pinned step by step by the model's failure transitions and `test_merge_message.py`.

### ENG-281 - https://github.com/NicholasKChoi/code-factory/pull/369 - base main - new - head 2b2e8c5bf5bea4d0c1de4f56f9000c6c9d4e1bf0

## Merge risk
**medium** - renames the CLI every agent push and rebase force-push goes through (public surface); same exits, and a revert undoes it

## Review focus
No hotspots: the retry decision is pinned across every URL form and push outcome by the model (including the 137 hard-kill status, which `subprocess` reports as a negative code and the port maps back), and `test_push.py` pins the real timeout and hang cases.

### ENG-299 - https://github.com/NicholasKChoi/code-factory/pull/370 - base main - new - head 1dd6bcddb48fb2b504f5467d430703f92dab3c8e

## Merge risk
**medium** - renames the CLI whose output picks the tech-lead model and the simplify step in every batch gate (public surface); same table, and a revert undoes it

## Review focus
No hotspots: a 20-line table lookup whose every output, including the unknown-word warning and the usage exit, is pinned by the model against both impls, and `test_gate.py` and `test_run_pass.py` pin the callers' handling of its exits.

### ENG-307 - https://github.com/NicholasKChoi/code-factory/pull/371 - base main - new - head dee30ce1150e4a3a0d353392c557047757dedf34

## Merge risk
**low** - test-only: no shipped file changes, and a revert fully undoes it

## Review focus
No hotspots: test-only change; the new checker hook is pinned by `test_modelcheck.py`, which proves both impls ran the file the hook returned.

## What I reviewed

- Scratch `tech-lead-ENG-271-ENG-307` at eng-307-drive-loop-model, with all eight branches. Each member's diff is `origin/main...<branch>`. Seven branches fork from c4a1099 and ENG-277 forks from 0e8336a (the current origin/main). Each holds only its own task's commits, so the stack check passes.
- I read every non-test diff in full: the shell and Python callers, the prompts, and each new `.py` against its deleted `.sh`. For the test-only ENG-307, I read the checker change and confirmed that no test methods were dropped from `test_drive_loop.py` (its helpers moved into `drive_loop_stubs.py`).
- LoC, all files and non-test files:
  - ENG-271: +584/-107, non-test +146/-85
  - ENG-272: +369/-77, non-test +81/-42
  - ENG-273: +1287/-271, non-test +398/-219
  - ENG-274: +313/-45, non-test +41/-39
  - ENG-277: +576/-238, non-test +280/-231
  - ENG-281: +397/-101, non-test +125/-99
  - ENG-299: +248/-73, non-test +56/-64
  - ENG-307: +3429/-299, no non-test lines
- I merged each branch onto origin/main with `git merge-tree` and searched the result for the name of each deleted `.sh`. Only test files still name them: archive-path copies, assertions that the file is gone, and allow-rule fixtures. No live caller in a prompt, a script, the bot, or the hook is left on a deleted script.
- Invariants checked:
  - Merging stays gated: no new create, ready, or merge call.
  - Plugin paths stay portable: every prompt edit uses `${CLAUDE_PLUGIN_ROOT}`.
  - State upgrades are never skipped: no `REPO.md` field, state format, or layout changes. The template TASK-GRAPH.md change is header prose only.
  - Rules agree across agents: the renamed script names are updated in every prompt that names them.
- `criticalPaths`: ENG-273 changes the `graph` call inside `checkout.sh` `read_rows`, so ENG-273 is rated medium and that line is its first Review focus entry. ENG-281 touches only a comment in `checkout.sh`.
- The suite passed at dee30ce (`batch-ENG-271-ENG-307-suite-2.md`). Simplify made no change to ENG-273.

## Non-blocking notes

- ENG-307 has a content conflict with origin/main in `tests/acceptance/test_drive_loop.py` (main moved after c4a1099). Several members also touch the same files: `run-pass.py` (ENG-273, ENG-274, ENG-299), `gate.py`, `manage.md`, `checkout.sh`, `rebase.sh`, `test_run_pass.py`, and `test_drive_loop.py` (ENG-271 and ENG-307). Whichever merges second will conflict. These are mechanical conflicts for the rebase path.
- ENG-273 adds `PORTED = ("graph",)` to `run-pass.py`. It only affects `check=True` calls, which are graph, lock, code-repo, next, and stale-body. ENG-299 calls `batch-risk` with `check=False` and writes its own `.py` text, so leaving it out of the tuple is correct. Later ports of a callee that run-pass calls with `check=True` need to add it there.
- The two ENG-273 Preview checks depend on CI's awk behaving like gawk. The `sh` model cases for the `\t` and `\\` escapes should be confirmed as run on the runner, not skipped.
- I put each PR body's attribution line above the `cf-stack` marker so that `pr.sh footer`, which replaces everything from the marker to the end, does not erase it.

## Verdict

verdict: OPENED
pr: ENG-271 364 ca6d284ce1985ae3c63510986294ee96ee3f6dfb new
pr: ENG-272 365 449a2a33cbc62b236889d485d0de53867c9d6f2d new
pr: ENG-273 366 16ff92f00cce9fd7ebb76730f0530a88e18023b7 new
pr: ENG-274 367 a9c25b609747b31fb0548924447a1386bc887e6e new
pr: ENG-277 368 136b90994a460aacb7f97c64814531a1ea6f553d new
pr: ENG-281 369 2b2e8c5bf5bea4d0c1de4f56f9000c6c9d4e1bf0 new
pr: ENG-299 370 1dd6bcddb48fb2b504f5467d430703f92dab3c8e new
pr: ENG-307 371 dee30ce1150e4a3a0d353392c557047757dedf34 new
