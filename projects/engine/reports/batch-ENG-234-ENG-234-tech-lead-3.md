# Tech-lead: batch ENG-234-ENG-234

Decision: no blockers, no untested hotspots. Pushed the branch and opened the draft PR.

## PRs (bottom to top)

- https://github.com/NicholasKChoi/code-factory/pull/321 - base `main` - new - head cd96fba44606fa0e2944340d6214654203639359

### Merge risk
**high** - changes which PRs the factory auto-merges into the base branch (the merge rule and open-PR pass now cover milestone PRs, and `merge.sh run` gains a refusal on every Auto-merge path); a PR merged in error is not undone by reverting this one.

### Review focus
- [`scripts/merge.sh:117-129`](https://github.com/NicholasKChoi/code-factory/pull/321/files#diff-21024571600f6f3ba6777cfcf1a7c5bb8173c89488a544e0f65f3b0de30a4c1aR117-R129) - if this check let through a stacked child still based on its parent's branch (a failed read or empty value compared as equal), Auto-merge would merge it into the parent's branch, which a revert on the base branch does not undo - check every failure path declines before `gh pr ready` - pinned by [`tests/acceptance/test_merge.py`: test_a_pr_not_based_on_base_branch_is_declined_before_ready](https://github.com/NicholasKChoi/code-factory/pull/321/files#diff-cd9e05b14e121aabd1d3382a974508c7a7e3ad27997866cd1cdaa81e427b4a86R117-R141)
- [`scripts/next.py:260-272`](https://github.com/NicholasKChoi/code-factory/pull/321/files#diff-2c97e87c4b8dba92f694b5f152af8aa0fbbd8371c2348544ee9c1f4ec0c7beffR260-R272) - a dropped or inverted `dependsOn` check makes the child of an open parent a candidate, so one pass would consider parent and child together - check ids with no graph row and every status other than `integrated` - pinned by [`tests/acceptance/test_next.py`: test_depends_on_holds_a_child_back_until_its_parent_row_is_integrated](https://github.com/NicholasKChoi/code-factory/pull/321/files#diff-f6144fdcadada704a05a48129f48f1ea2dbc2b4ee074d423e303fe93f29428e9R816-R830)

## Reviewed

- Range: b191f7dbd729a7f736e675b1fb6597ae5c00c749...cd96fba44606fa0e2944340d6214654203639359 (4 commits)
- Files: commands/manage.md, docs/guide.md, pipelines/retro.md, scripts/merge.sh, scripts/next.py, tests/acceptance/test_load_budget.py, test_merge.py, test_next.py, test_next_property.py
- LoC: +267/-73 total; +105/-56 outside tests
- Checks made: INVARIANTS.md (Merging stays gated: every merge still goes through Auto-merge and `merge.sh run`, which now refuses more; Rules agree across agents: the Mode `merge` and open-PR pass statements agree; Plugin paths stay portable: `${CLAUDE_PLUGIN_ROOT}` used). No open questions in PROJECT.md. No schema or state-format change, so no migration is needed. `merge.sh` fails closed on a failed base read, a missing REPO.md, or an empty `baseBranch`, and the decline path runs `merge-message.sh clean`. The Rebases Auto-merge caller that now runs in the open-PR pass is existing machinery, which Batch gate step 5 and reconcile 0.2 already run in drive passes, so it adds no new concurrency. Stack check: a standalone PR on `main` whose diff holds only this task's commits. No issue line, because the ticket Source names no GitHub issue.

## Non-blocking notes

- `scripts/next.py` `merge_candidates` holds back any row whose `dependsOn` row is in the graph with a status other than `integrated`, `discarded` and `superseded` included. A live in_review row depending on a discarded or superseded row (no producer cited) would never get the automatic retry and would fall to the owner. This fails safe.
- `merge.sh` resolves REPO.md through `<project-dir>/../../REPO.md`, a path the kernel resolves, while `next.py` uses a lexical dirname. These differ only when the project dir is a symlink, which no caller passes.

## Verdict
verdict: OPENED
pr: ENG-234 321 cd96fba44606fa0e2944340d6214654203639359 new
