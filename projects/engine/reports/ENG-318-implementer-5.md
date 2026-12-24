# ENG-318 implementer report (rework 1)

- Ticket ENG-318, branch `eng-318-refresh-milestone-prs-behind-base`, tip `58e578280f4f8e5669c0a11751e6a45b1b1b5e54`, base origin/main.
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-318-refresh-milestone-prs-behind-base`

## Files touched

- `tests/acceptance/test_merge.py`: in `test_a_milestone_row_is_refreshed_unless_a_live_row_with_a_pr_depends_on_it`, each subtest resets the checkpoint to `{"openPRs": {"12": {"headSha": PIN}}}` before the refresh, so the recorded head goes from `PIN` to `NEW` on every pushing row. No production change.

Two commits: 629a676b (reset), 58e57828 (drops the extra `== PIN` assertion, see Deviation).

## Rework checklist

- [x] reset checkpoint per subtest; the M8 break fails at test_merge.py:491 on every `puts == 1` row (awaiting_merge included).
- [x] claim rows for :468 added below.

Deviation: the fix also asked for an assertion `headSha == PIN` before the refresh. It checks a value the test just wrote, and no production break can fail it, so the mutation rule requires deleting it. The `write_checkpoint` with the `PIN` literal is the guarantee. Reset kept.

## Tests

`python3 -m unittest test_merge.MergeRefreshTest` (from tests/acceptance): 12 OK. No acceptance spec file added or edited beyond this unit-style test file. Pre-existing tests edited this pass: none.

## Doc claims

None added or changed this pass.

## Mutation checks

`at 58e578280f4f8e5669c0a11751e6a45b1b1b5e54 a13919e6457c6211`

All breaks ran in scratch `mutate-eng-318` (removed afterwards), each reset with `git checkout -- <file>` and `git diff --exit-code` (exit 0 every time). `tree-record.py` on the task checkout before and after: empty status listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times, so they match. No provisioning needed (stdlib only, no codegen). Breaks are in `scripts/refresh.py`; failing lines are in `tests/acceptance/test_merge.py`.

| item | break | alternative | failing line |
|---|---|---|---|
| tests/acceptance/test_merge.py:468 | M1: `refresh.py:61` `if other_pr and other_status not in RETIRED and tid in` -> `if False and tid in` | | tests/acceptance/test_merge.py:488 (rows "dependent with a pr", "dependent among several deps") |
| tests/acceptance/test_merge.py:483 | M5: `refresh.py:61` loop preceded by an unconditional skip "graph row milestone is M1, not none" (the base behavior) | the base behavior | tests/acceptance/test_merge.py:488 ("milestone in_review", "milestone awaiting_merge") |
| tests/acceptance/test_merge.py:488 | M4: `tid in state.deps(...)` -> `tid in other_deps` (substring match) | substring instead of whole id | tests/acceptance/test_merge.py:488 ("row depending on another id") |
| tests/acceptance/test_merge.py:490 | M7: `refresh.py:178` return prints `head` not `new` | | tests/acceptance/test_merge.py:490 |
| tests/acceptance/test_merge.py:491 | M8: `refresh.py:177` `write_head(project, pr, new)` -> `write_head(project, pr, head)` | | tests/acceptance/test_merge.py:491 (every `puts == 1` row, awaiting_merge included) |
| tests/acceptance/test_merge.py:493 | M9: skip message split over two lines | | tests/acceptance/test_merge.py:411 (`assert_skip`, called from 493) |
| tests/acceptance/test_merge.py:494 | M10: skip names this row (`tid`) not the dependent | | tests/acceptance/test_merge.py:494 |
| tests/acceptance/test_merge.py:495 | M11: a `gh("pr", "view", pr)` call before the skip | | tests/acceptance/test_merge.py:495 |
| tests/acceptance/test_merge.py:496 | M12: `write_head` before the skip | | tests/acceptance/test_merge.py:496 |
| claim tests/acceptance/test_merge.py:468 a milestone row is refreshed | M5 | the base behavior | tests/acceptance/test_merge.py:488 |
| claim tests/acceptance/test_merge.py:468 not when a live row with a pr depends on it | M1 | | tests/acceptance/test_merge.py:488 |
| claim tests/acceptance/test_merge.py:468 live (retired dependents do not block), integrated | `RETIRED` without "integrated" | | tests/acceptance/test_merge.py:488 (row "dependent integrated") |
| claim tests/acceptance/test_merge.py:468 live (retired dependents do not block), superseded | `RETIRED` without "superseded" | | tests/acceptance/test_merge.py:488 (row "dependent superseded") |
| claim tests/acceptance/test_merge.py:468 live (retired dependents do not block), discarded | `RETIRED` without "discarded" | | tests/acceptance/test_merge.py:488 (row "dependent discarded") |
| claim tests/acceptance/test_merge.py:468 with a pr | M3: `other_pr and` dropped from the condition | | tests/acceptance/test_merge.py:488 (row "dependent with no pr") |

The earlier-requested `RETIRED = ()` form is covered by the three single-status breaks, each failing its own row. The failing line for the integrated/superseded/discarded breaks is :488, where the line after the `puts` count lives (the earlier report named :487 before the removed assertion shifted lines).

## Build, lint, codegen

Codegen and build unset. `python3 -m py_compile tests/acceptance/test_merge.py` clean. `test_merge.MergeRefreshTest` 12 OK. Not re-run: full lint chain, `commands.unit`, whole acceptance suite (unchanged production code; test-only edit).

## Invariant check

Merging stays gated: upheld, no production change.

## Unverified assumptions added

None.

## Defects fixed / Out-of-scope findings

None.

## Verdict

verdict: needs_review
tip: 58e578280f4f8e5669c0a11751e6a45b1b1b5e54
