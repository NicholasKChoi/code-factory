# Tech-lead: batch ENG-078-ENG-078

## Decision
PRs opened. No blockers, no untested hotspots.

## PRs (bottom to top)
- https://github.com/NicholasKChoi/code-factory/pull/127 - base `main` - new - head b987219083482cec64eedc534fcfa2421abfa818 (draft)

### Merge risk
**medium** - adds a base allow rule and a new script CLI that fast-forwards the owner's main checkout headlessly; backward-compatible, and a revert stops future pulls (a pull already made is a plain fast-forward to origin's tip, recoverable from the reflog)

### Review focus
- [`scripts/pull-main.sh:36-45`](https://github.com/NicholasKChoi/code-factory/pull/127/files#diff-b4b44d103f51fa4a3d1cf71d391d26e12e15190466e62e5648b5e31190b7eb62R36-R45) - a guard that misses an in-progress operation, a wrong branch, or a staged change would let a headless reconcile move the owner's working checkout under them mid-task - check each guard reads git's state through a variable so a git failure stops the script, and that the marker list covers every operation git can leave half-done - pinned by [`tests/acceptance/test_pull_main.py`: PullMainSkipTest test_skips_* rows and test_a_failing_git_guard_stops_the_script_without_pulling](https://github.com/NicholasKChoi/code-factory/pull/127/files#diff-1c0f9b40f24661dda5d7d70795e93f14c9d868676aa449caa6427d2b64ff4dbfR95-R177)

## Reviewed
- Range: 5b13349 (merge-base with origin/main)...b987219, 4 commits.
- Files: CHANGELOG.md, commands/init.md, commands/manage.md, commands/upgrade.md, scripts/allow.sh, scripts/pull-main.sh, tests/acceptance/test_allow_coverage.py, tests/acceptance/test_pull_main.py.
- LoC: +267/-8 total; +83/-6 reviewable, excluding tests.
- Checks: invariants (rules agree across agents: every base-script list in init.md and upgrade.md updated, no other list found in agents/commands/pipelines/references/docs; state upgrades: no field or format change; merging stays gated: no gh pr calls added; plugin paths: `${CLAUDE_PLUGIN_ROOT}` used). Fail-closed guards (LESSONS): each guard assigns git output before testing it, under `set -e`. Ran test_pull_main and test_allow_coverage in the scratch: 33 tests OK. Branch merges cleanly onto the current origin/main 032f910 (`git merge-tree`).

## Non-blocking notes
- The usage header and the marker loop include `REVERT_HEAD`, but no test row covers a revert in progress, so dropping that marker would not fail a test. The ticket's criteria did not list it.
- `git fetch` runs under a 60 s timeout with no `GIT_TERMINAL_PROMPT=0`. An origin that prompts for credentials stalls the reconcile for up to 60 s before it skips with `fetch failed`.
- `git merge --ff-only` runs the owner's `post-merge` hook, if one exists, in the main checkout.
- The prompts a running manager already loaded stay stale after a pull (out of scope by the ticket).
- The PR branch sits on 5b13349; origin/main has since moved to 032f910 (it merges cleanly).
- On merge: the ticket's REPO.md Conventions bullet rewrite is pending for the manager.
