# ENG-318 spec gate (report 2)

ticket-lint on origin/main printed no errors or warnings.

Checked against origin/main:
- `scripts/refresh.py` `graph_row` exists. It lists `pr milestone status`, skips milestone != none, and its status check matches the ticket.
- `state.deps` exists in `scripts/state.py`. `graph.py` has a `dependsOn` column and a retired-status regex of `integrated|superseded|discarded`, which matches the ticket's set.
- The `merge.py` header `refresh` paragraph says "standalone PR" and "milestone none", as the ticket states.
- The "milestone row" row exists in `test_selection_checks_row_and_decline_before_any_gh_call`, as the ticket states.
- `references/manage/merge.md` and `references/manage/prs.md` mention `merge.py refresh` but state no standalone restriction, so no other doc goes stale.
- No criticalPaths entry applies, so `standard` risk holds. The invariant "Merging stays gated" is named, and the change adds no gh pr create, ready, or merge call.

## Notes
- The test helper `rows()` in `tests/acceptance/test_merge.py` writes an empty `dependsOn` column. The dependent-row tests need it extended to take a dependsOn value and a blank pr. Scope's "Tests" bullet covers this implicitly.
- Depends on ENG-316 (simplify rebases). It shares no file with this change, as far as I can see. If it is only there to serialize work, that is harmless. Otherwise drop it.
- Criterion 2 does not require the skip to name the dependent's id, though Scope does. The skip text is stderr or log only, so this is non-blocking.
- Unverified assumption `update-branch` on a milestone PR is listed. The tests fake `gh`, so that is correct.

## Verdict
verdict: READY
