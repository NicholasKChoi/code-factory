# ENG-318 implementer report

- Ticket ENG-318, branch `eng-318-refresh-milestone-prs-behind-base`, tip `c88c9c80b11e5aefac65733ab53f3a6b752384aa`, base origin/main 998df6f3.
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-318-refresh-milestone-prs-behind-base`

## Files touched

- `scripts/refresh.py`: `graph_row` lists `pr status dependsOn`, drops the milestone skip, and skips (before any gh call) when another row with a `pr`, not integrated/superseded/discarded, lists this row's id in `dependsOn` (via `state.deps`); the skip names the dependent. Added `RETIRED`.
- `scripts/merge.py`: `refresh` header paragraph says "a PR" (not standalone), any milestone, and adds the dependent-row skip statement.
- `tests/acceptance/test_merge.py`: `rows` helper takes an optional dependsOn; selection test "milestone row" replaced by "row with a live dependent" (skip table); new `test_a_milestone_row_is_refreshed_unless_a_live_row_with_a_pr_depends_on_it` (9 rows).

## Tests

- `test_merge*.py`: 214 OK. `test_next*.py`: 147 OK (2 skipped, hypothesis absent). `test_allow_coverage.py` 20 OK, `test_load_budget.py` 8 OK. py_compile of scripts and tests clean.
- Invariants encoded: a milestone row (in_review or awaiting_merge) with no live dependent gets one PUT and its new head recorded; a live dependent with a pr (any of several deps) skips with exit 0, one stderr line naming it, no gh call, no file change; integrated, superseded, discarded, and pr-less dependents and a row depending on a prefix-similar id (ENG-0910) do not block.
- Pre-existing tests edited: `test_merge.py:test_selection_checks_row_and_decline_before_any_gh_call`, row "milestone row" replaced by "row with a live dependent" (the ticket's Scope names this change). Other cases (no row, two rows, tested row, declines, closed PR, other base, not behind, same-tip dedupe) are unedited and pass. No acceptance spec file was added.

## Doc claims

- `scripts/merge.py` header: "refresh: brings a PR declined checks-failed up to date with the base" and "status in_review or awaiting_merge, of any milestone", true by `refresh.graph_row`.
- "skip when another row with a pr, whose status is not integrated, superseded, or discarded, lists the row's id in dependsOn: that PR has an open PR above it, which update-branch would leave behind", true by the final loop in `refresh.graph_row` and `RETIRED`.

## Bug regression

Test `test_a_milestone_row_is_refreshed_unless_a_live_row_with_a_pr_depends_on_it`, run at base 998df6f3 in scratch `regress-eng-318` (removed after): `python3 -m unittest test_merge.MergeRefreshTest.test_a_milestone_row_is_refreshed_unless_a_live_row_with_a_pr_depends_on_it` from `tests/acceptance`. It failed with `AssertionError: 0 != 1 : merge.py refresh: #12 skipped: graph row milestone is 'M1', not none` (rows "milestone in_review" and "milestone awaiting_merge"), and the dependent rows failed on the missing name `ENG-092`.

## Mutation checks

`at c88c9c80b11e5aefac65733ab53f3a6b752384aa 4bd0588fbe96d513`

All breaks ran in scratch `mutate-eng-318` (removed afterward). `tree-record.py` on the task checkout before and after: status listing empty, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times, so they match. No provisioning was needed (stdlib only, no codegen). Breaks are in `scripts/refresh.py`; failing lines are in `tests/acceptance/test_merge.py`.

| item | break | alternative | failing line |
|---|---|---|---|
| tests/acceptance/test_merge.py:468 | M1: dependent check `if False:` | | tests/acceptance/test_merge.py:487 (row "dependent with a pr") |
| tests/acceptance/test_merge.py:483 | M5: milestone skip reinstated (reads milestone via graph get) | the base behavior | tests/acceptance/test_merge.py:487 ("milestone in_review") |
| tests/acceptance/test_merge.py:487 | M4: `tid in other_deps` substring match | substring instead of whole id | tests/acceptance/test_merge.py:487 ("row depending on another id"); M2 (retired ignored), M3 (`other_pr and` dropped), M6 (first dep only) also fail it on their own rows |
| tests/acceptance/test_merge.py:489 | M7: stdout prints the old head | | tests/acceptance/test_merge.py:489 |
| tests/acceptance/test_merge.py:490 | M8: the old head recorded instead of the new | | tests/acceptance/test_merge.py:490 |
| tests/acceptance/test_merge.py:492 | M9: the skip message spans two lines | | tests/acceptance/test_merge.py:411 (`assert_skip`, called from 492) |
| tests/acceptance/test_merge.py:493 | M10: the skip names this row, not the dependent | | tests/acceptance/test_merge.py:493 |
| tests/acceptance/test_merge.py:494 | M11: a gh call before the skip | | tests/acceptance/test_merge.py:494 |
| tests/acceptance/test_merge.py:495 | M12: a file written before the skip | | tests/acceptance/test_merge.py:495 |
| claim tests/acceptance/test_merge.py:468 a milestone row is refreshed | M5 | the base behavior | tests/acceptance/test_merge.py:487 |
| claim tests/acceptance/test_merge.py:468 not when a live row with a pr depends on it | M1 | | tests/acceptance/test_merge.py:487 |

The retired claim ("integrated, superseded, discarded") runs per row; M2 fails each retired row at 487 (integrated and superseded shown failing in the run).

## Build, lint, codegen

Codegen and build are unset. The lint command's parts relevant here (py_compile, allow-coverage, load-budget) pass. Not run: the full `commands.lint` chain (shellcheck absent; `migration-check.py`), `commands.unit` (bot tests, unrelated), and the whole acceptance suite (acceptance-test's job). `git status` is clean after the commit; `git diff --stat origin/main` shows only the three files above.

## Invariant check

Merging stays gated: upheld, no ready, merge, or PR-open call added (the test's FORBIDDEN gh check still passes). Rules agree across agents: no other statement of the standalone-only refresh rule in commands, agents, pipelines, or references was changed; the ticket says the search found none.

## Unverified assumptions added

None beyond the ticket's own (`update-branch` on a milestone PR; faked by the stub gh's `*update-branch*` case).

## Defects fixed in code this ticket changes

None beyond the ticket's bug.

## Out-of-scope findings

None.

## Verdict

verdict: needs_review
tip: c88c9c80b11e5aefac65733ab53f3a6b752384aa
