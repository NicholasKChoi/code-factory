# ENG-318: Refresh a checks-failed milestone PR that has no PR above it

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Merging stays gated (scripts/**; the change adds no ready, merge, or PR-open call)
- **Unverified assumptions**: `PUT pulls/<n>/update-branch` merges the base into the head of a PR of any milestone exactly as it does for a standalone one, and a PR whose base is `baseBranch` accepts it
- **LOC estimate**: 30 (`scripts/refresh.py` graph_row and its caller; the `refresh` paragraph of the `scripts/merge.py` header)
- **Depends on**: ENG-316
- **On merge**: none
- **Source**: BACKLOG standalone bug "merge.py's base-merge refresh skips every PR whose graph row has a milestone" (owner via session, 2026-12-22); related `(milestone)` item "merge.sh refresh still refuses milestone rows" (Q212, 2026-12-18)

## Context

`merge.py refresh` (`scripts/refresh.py`, `graph_row`) skips any PR whose graph row has a milestone other than `none`, and `scripts/reconcile.py` selects a `behind` rebase only for an `in_review` PR whose `mergeStateStatus` reads DIRTY or BEHIND. A milestone PR that is behind `baseBranch` but not conflicting, or whose row is `awaiting_merge`, therefore never gets a base merge, and when its checks fail on the stale base its `checks-failed` decline is never retried at a fresh head. The skip exists because `update-branch` on the bottom of a stack gives it a new head and leaves the PRs above it behind; a milestone PR with no open PR above it has no such cost. The existing Rebases rules (`scripts/rebases.py`) already rebase the PRs above a moved branch, but only when a manager step calls them, which `refresh` does not.

### Cause

`scripts/refresh.py` `graph_row` raises Skip when the row's milestone is not `none`. The tests (`tests/acceptance/test_merge.py`, `test_selection_checks_row_and_decline_before_any_gh_call`, row "milestone row") pin that skip, so no gate caught the gap. Same defect elsewhere: `scripts/reconcile.py` run step 0.5 limits `behind` to `in_review` rows; that gap is not milestone-specific and stays out of scope.

Docs: `scripts/merge.py` `refresh` paragraph of the header

## Scope

- `scripts/refresh.py`: `graph_row` accepts a row of any milestone (the one-row, status `in_review` or `awaiting_merge` rules stay). Add a skip for a PR that has an open PR above it: any graph row, not `integrated`, `superseded`, or `discarded`, that has a `pr` and lists this row's id in its `dependsOn` (use `state.deps`; read it through the same `graph.py list` call, adding the columns it needs). The skip names the dependent's id. The standalone path (no such row) behaves as today. The gate order inside `refresh` (graph, decline, checkpoint, gh view, record, dedupe, compare, PUT) stays; the new skip belongs with the graph checks, before any gh call.
- `scripts/merge.py` header, `refresh` paragraph: it says "standalone PR" and "milestone none"; rewrite to the new rule (any milestone; skipped when a row with a PR depends on it). Name the statements, not the wording.
- Other docs: the search of the manager command and its references found no statement restricting refresh to standalone PRs (they defer to the `merge.py` header), so only that header changes. The module docstring of `scripts/refresh.py` names no milestone rule.
- Tests: `tests/acceptance/test_merge.py`. The "milestone row" row of the selection test changes its expectation (a milestone row with no dependent is now refreshed) and moves out of the skip table; any other test keeps its expected value. Examples the search found: `test_selection_checks_row_and_decline_before_any_gh_call`.

**Out of scope:** refreshing a PR that has an open PR above it (the Rebases path owns stacks; the owner's open stack-rule question stays on BACKLOG); widening reconcile's `behind` selection to `awaiting_merge` rows or to PRs that read CLEAN or BLOCKED while behind; any rebase of a milestone PR (`rebases.py` already handles DIRTY/BEHIND `in_review` ones); changing `read_pr`'s base-must-be-`baseBranch` skip.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] A milestone-row PR (row milestone not `none`, status `in_review` or `awaiting_merge`) declined `checks-failed` at its head, behind the base, with no row that has a PR depending on it, gets exactly one update-branch PUT and its new head recorded, as a standalone PR does; a test fails at the base, which skips it.
- [ ] The same PR is skipped (exit 0, nothing on stdout, no gh call, no file written) when another non-retired graph row with a `pr` lists its id in `dependsOn`; a test covers it, and a mutation that drops the dependent check makes it fail.
- [ ] A dependent row that is `integrated`, `superseded`, or `discarded`, or that has no `pr`, does not block the refresh; a test covers each.
- [ ] Every pre-existing refresh skip and failure case (no row, two rows, row status not in_review or awaiting_merge, decline not checks-failed with a head, closed PR, base other than `baseBranch`, not behind, dedupe at the same base tip) still holds for milestone rows.
- [ ] The `refresh` paragraph of the `merge.py` header states the new rule and no longer says the refresh is for standalone PRs only (review-checked prose).
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Rework 1 - 2026-12-23 (review)
Source: reports/ENG-318-review-4.md; passed tips: none; bounced tip: c88c9c80b11e5aefac65733ab53f3a6b752384aa

### Required fixes
- [ ] tests/acceptance/test_merge.py:490 - reset the checkpoint to `{"openPRs": {"12": {"headSha": PIN}}}` at the start of each subtest and assert `headSha == PIN` before the refresh, so the value goes from `PIN` to `NEW` on every pushing row. Record the break `scripts/refresh.py:177` `write_head(project, pr, new)` -> `write_head(project, pr, head)` failing at :490 on every `puts == 1` row (awaiting_merge included).
- [ ] tests/acceptance/test_merge.py:468 - add claim rows to the Mutation checks record: `claim tests/acceptance/test_merge.py:468 live (retired dependents do not block)`, with a break dropping each retired status (or emptying `RETIRED`) failing at :487 on the integrated, superseded and discarded rows; and `claim tests/acceptance/test_merge.py:468 with a pr`, with M3 (`other_pr and` dropped) failing at :487 on "dependent with no pr".

## Rework 2 - 2026-12-23 (babysit)
Source: reports/pr-404-babysitter-1.md; passed tips: review-6 and acceptance-test-7 and suite at 58e578280f4f8e5669c0a11751e6a45b1b1b5e54; bounced tip: 58e578280f4f8e5669c0a11751e6a45b1b1b5e54 (CI on PR #404)

### Findings
- CI acceptance shard 3 fails deterministically: `tests/acceptance/test_plugin_callers.py` `CallerTest.test_each_caller_runs_its_callee_from_a_py_alone_or_beside_its_sh`, caller `refresh.py`, callee `graph`, both variants (`alone` and `both`): "AssertionError: 1 != 0" (the callee run exits 1). The change to `scripts/refresh.py` `graph_row` (which now reads the graph for dependents) is the likely cause.

### Required fixes
- [x] Reproduce locally with `python3 -m unittest tests.acceptance.test_plugin_callers` (or `python3 scripts/test-parallel.py`) and fix `scripts/refresh.py` (or the test's fixture graph) so the callee `graph` call exits 0 in both variants, without weakening the new dependents rule. Run the whole acceptance suite before handing off.
