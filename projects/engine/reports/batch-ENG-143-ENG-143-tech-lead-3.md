# Tech-lead: batch ENG-143-ENG-143

## Decision
No blockers, no untested hotspots. Draft PR opened.

## PRs
- https://github.com/NicholasKChoi/code-factory/pull/206 - base `main` - new - head 0a9efc9f09297a1d4edfc1526fc91fbd9560a41f

### Merge risk
**high** - adds a path that force-pushes open PR branches on origin, an external side effect a revert of this code does not undo.

### Review focus
- [`scripts/rebase.sh:203-224`](https://github.com/NicholasKChoi/code-factory/pull/206/files#diff-f5410281afaafce8468ac3b84a6bb200a4e1e334f659a4422c07066780a1d0aaR203-R224) - a qualification check that passes too much (an `awaiting_merge` row, a milestone row, a `CLEAN` PR) force-pushes a PR a human is reviewing or one that needed nothing - check that every refused case stops before the push and the graph read fails closed - pinned by [`tests/acceptance/test_rebase.py`: test_only_an_in_review_standalone_row_reading_dirty_or_behind_is_pushed](https://github.com/NicholasKChoi/code-factory/pull/206/files#diff-a561ee3410c7f90fd86636978f37873c754c074e37076bba815840c62cd4959cR410-R432)
- [`scripts/rebase.sh:236-243`](https://github.com/NicholasKChoi/code-factory/pull/206/files#diff-f5410281afaafce8468ac3b84a6bb200a4e1e334f659a4422c07066780a1d0aaR236-R243) - if the expected tip is not compared with the fetched origin tip, a rework commit that exists only in the task checkout is left out of the rebased head the factory records - check the comparison runs before the merge base is taken and before any push - pinned by [`tests/acceptance/test_rebase.py`: test_expected_tip_other_than_the_fetched_origin_tip_pushes_nothing](https://github.com/NicholasKChoi/code-factory/pull/206/files#diff-a561ee3410c7f90fd86636978f37873c754c074e37076bba815840c62cd4959cR434-R442)
- [`scripts/checkout.sh:456-460`](https://github.com/NicholasKChoi/code-factory/pull/206/files#diff-9a1f27ce003993721c6eeb3f2cdbe635c853ad9a92edba83ffc896f949f164fbR456-R460) - a reset that fires whenever origin diverged would discard an unpushed local commit in a task checkout - check it fires only when the local tip equals the origin tip held before this call's fetch - pinned by [`tests/acceptance/test_checkout.py`: test_origin_rewritten_under_a_local_commit_still_stops_at_the_guard](https://github.com/NicholasKChoi/code-factory/pull/206/files#diff-6173be227183c758ee387210a8651b2b8d9cd819b81c9d257fa048a88316099aR952-R956)

## Reviewed
- Range: 3af2768 (merge base with origin/main)..0a9efc9, 3 commits.
- 12 files, +398/-47; reviewable (non-test) +165/-40.
- Ran test_rebase.py (24 tests) and test_checkout.py (170 tests) in the scratch: all pass.
- Base drift: origin/main is one commit ahead (0935cf6, touches CHANGELOG.md, docs/guide.md, bot/, pipelines/discovery.md). `git merge-tree` of origin/main and the tip: no conflict. Stated in the PR body.

## Non-blocking notes
- No invariant violation found: no new gh pr create/ready/merge path (Merging stays gated); `${CLAUDE_PLUGIN_ROOT}` used in the manage.md additions; the stack-only statements in init.md, upgrade.md, allow.sh, pass-context.sh, README.md, docs/guide.md were updated; agents/tech-lead.md, agents/rebase.md, and references/common.md own-commit check stay consistent with the new reset (the own-commit list is empty before and after it).
- `lastBaseSha` has no reader besides reconcile 0.2, so holding it on `UNKNOWN` costs only a repeated batched read.
- `decide_reconcile` is not a listed `criticalPaths` symbol of checkout.sh, so it did not set the rating; the force-push side effect did.
- The manage.md 0.4/0.5 prose (UNKNOWN hold, run-log retry rule) has no test by nature; `rebase.sh` re-checks the selection, so a prose slip cannot push a refused PR.
- The ticket's owner open question (conflicting behind PRs) is kept with the owner as the ticket states; not answered unilaterally.
