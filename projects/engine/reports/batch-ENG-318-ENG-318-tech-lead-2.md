# Tech-lead report, batch ENG-318-ENG-318

Decision: no blockers, no untested hotspots. Opened the draft PR.

- https://github.com/NicholasKChoi/code-factory/pull/404, base main, new, head 58e578280f4f8e5669c0a11751e6a45b1b1b5e54

## Merge risk
**low** - a revert fully undoes it, no public surface or critical path changes, and acceptance tests pin each skip and refresh case.

## Review focus
No hotspots: the changed skip logic in `graph_row` is pinned case by case by `test_a_milestone_row_is_refreshed_unless_a_live_row_with_a_pr_depends_on_it`, and it only widens a skip-or-refresh decision.

Reviewed: merge-base with origin/main to 58e5782; scripts/merge.py (doc header), scripts/refresh.py, tests/acceptance/test_merge.py; +47/-12.

Notes (non-blocking): the TASK-GRAPH row for ENG-318 lists milestone none, so the Summary describes the refresh as covering any milestone, which matches the diff. Refresh only calls update-branch, so it does not touch the merge-gating invariant.

## Verdict
verdict: OPENED
pr: ENG-318 404 58e578280f4f8e5669c0a11751e6a45b1b1b5e54 new
