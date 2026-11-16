# Tech-lead: batch ENG-036-ENG-036

## Decision
APPROVE. Draft PR opened. No blockers and no untested hotspots.

## PRs (bottom to top)
- https://github.com/NicholasKChoi/code-factory/pull/88
  - base: main
  - status: new
  - head pushed: 2a035a78a084436ea73c712c38e0c2685e539ead

### Merge risk
**medium** - changes what the `checkout.sh task` CLI does on a diverged branch (it now rewrites local history where it used to stop); exit codes stay compatible, it touches no `criticalPaths` symbol, and a revert undoes it.

### Review focus
- [`scripts/checkout.sh:399-417`](https://github.com/NicholasKChoi/code-factory/pull/88/files#diff-9a1f27ce003993721c6eeb3f2cdbe635c853ad9a92edba83ffc896f949f164fbR399-R417) - if an ancestry or membership read is wrong, the guard lets a squash-merged lower branch's commits through, and the rebase brings back a line that origin's later history deleted, exiting 0 - check that every `+` cherry line is tested against `<prev>..<local>` and that a failed read exits instead of passing - pinned by [`tests/acceptance/test_checkout.py`: test_squash_merged_lower_commits_under_the_previous_origin_tip_exit_4_unreplayed](https://github.com/NicholasKChoi/code-factory/pull/88/files#diff-6173be227183c758ee387210a8651b2b8d9cd819b81c9d257fa048a88316099aR857-R880)
- [`scripts/checkout.sh:427-444`](https://github.com/NicholasKChoi/code-factory/pull/88/files#diff-9a1f27ce003993721c6eeb3f2cdbe635c853ad9a92edba83ffc896f949f164fbR427-R444) - after a failed rebase, a skipped or failed abort leaves the task checkout mid-rebase or with HEAD on the wrong ref, and the next agent works on a half-applied branch - check that the abort runs before the tip and HEAD checks and that the original branch or detached HEAD is restored - pinned by [`tests/acceptance/test_checkout.py`: test_conflicting_replay_from_another_head_restores_that_head](https://github.com/NicholasKChoi/code-factory/pull/88/files#diff-6173be227183c758ee387210a8651b2b8d9cd819b81c9d257fa048a88316099aR778-R793) and test_failing_replay_steps_exit_non_zero_leaving_the_branch

## What I reviewed
- Commit range: origin/main d8c02d2..2a035a7 (3 commits: a1fec1e, 661567f, 2a035a7).
- Files:
  - scripts/checkout.sh +85/-19
  - commands/manage.md +63/-5
  - agents/tech-lead.md +9/-4
  - CHANGELOG.md +14
  - tests/acceptance/test_checkout.py +185/-19
- Reviewable LoC: +157/-28, with tests and CHANGELOG excluded.
- Invariants:
  - "Merging stays gated": no new `gh pr` create, ready, or merge calls.
  - "Rules agree across agents": manage.md and tech-lead.md agree. A grep of agents/, commands/, pipelines/, references/, docs/, and README.md found no remaining statement that a divergence always exits 4, or that a plain push suffices without the sync.
  - Plugin paths use `${CLAUDE_PLUGIN_ROOT}`.
  - No state migration is needed.
- The changed functions (`decide_reconcile`, `reconcile`, `cmd_task`, `reconcile_existing`, `reconcile_and_fetch`, and the new helpers) are outside the `criticalPaths` symbols (`read_rows`, `judge_checkout`, `clear_scratch_path`).
- Stack: one branch on main. The PR body has no issue line because the ticket Source is BACKLOG, not a GitHub issue.

## Non-blocking notes
- A replay can run inside an agent's own `checkout.sh task` call, for example an implementer starting rework after the babysitter moved origin. That call does not run the manager's own-commit patch-id check, and the later Batch gate step 1 sync then sees nothing to sync. A clean rebase that changed a task's own commits (shifted context, or a commit the rebase drops because it became empty) therefore goes through without the human-stop the manager path applies. The guard still holds, and suite and acceptance-test run on the result, so this is not a blocker. If the owner wants the stop on every path, the agent prompts could treat an `updated` line from a rework call as needing the same check.
- The rebase uses git's default `--empty=drop`, so a local commit whose change origin already holds under a different patch is dropped silently. The manager's own-commit check catches this on its path. The same caveat as the note above applies to agent-initiated calls.
