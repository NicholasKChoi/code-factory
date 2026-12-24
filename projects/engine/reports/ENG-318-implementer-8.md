# ENG-318 implementer report 8 (Rework 2, babysit)

- Ticket: ENG-318
- Branch: eng-318-refresh-milestone-prs-behind-base
- Tip: db09b31716a7e95395e673a9a0f27d9b049dad86 (one commit on top of 58e578280f4f8e5669c0a11751e6a45b1b1b5e54; local only, not pushed)
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-318-refresh-milestone-prs-behind-base

`checkout.py task` reused the checkout at 58e57828 (tip unchanged, so the own-commit check was skipped; the pre-call own-commit list was empty).

## Cause and fix

I reproduced the failure with `python3 -m unittest discover -s tests/acceptance -p test_plugin_callers.py`. The test failed with `refresh.Skip: graph row status is 'none', not in_review or awaiting_merge` in both variants. The callee stub in `tests/acceptance/test_plugin_callers.py` `CallerTest.rows` (refresh.py/graph row) still printed the old columns `pr milestone status` (`ENG-1\t7\tnone\tin_review`) and expected argv `list pr milestone status`. `graph_row` now lists `pr status dependsOn`, so it read `none` as the status. The fix brings the fixture to the new columns: stub output `ENG-1\t7\tin_review\tnone`, expected argv `[G, "list", "pr", "status", "dependsOn"]`. `scripts/refresh.py` is unchanged, so the dependents rule is not weakened.

## Files touched

- tests/acceptance/test_plugin_callers.py: refresh.py/graph caller row matches the new `graph.py list` columns.

## Tests run

- `test_plugin_callers.py`: 3 tests, OK (it failed with 2 subtest failures before the fix).
- Whole acceptance suite, `python3 scripts/test-parallel.py`: 156/156 modules passed in 349s.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 163 tests, OK, 66 skipped. The skips are the discord.py tests; REPO.md says that package is absent locally and installed in CI.
- Invariant encoded: refresh.py calls the graph callee through `plugin.script_cmd` with `list pr status dependsOn`, and the call works whether `graph.py` sits alone or beside `graph.sh`.

## Pre-existing tests edited

- `tests/acceptance/test_plugin_callers.py:CallerTest.test_each_caller_runs_its_callee_from_a_py_alone_or_beside_its_sh`, row (refresh.py, graph): the stub stdout and the expected argv now use the new column list. The Rework 2 Required fix allows it ("fix `scripts/refresh.py` (or the test's fixture graph)"). Its expected result (`None`) is unchanged.

## Doc claims

None added or changed.

## Pinned outputs

None.

## Bug regression

There is no new regression test in this pass. The ticket's regression test (`test_merge.py:468`) and its run at the base are recorded in ENG-318-implementer-3 and implementer-5, and this pass leaves them unchanged.

## Mutation checks

`at db09b31716a7e95395e673a9a0f27d9b049dad86 a02f3e1db09ce8bc`

The `test_merge.py` items below are textually unchanged since implementer-5, at the same lines. Their breaks and failing lines come from that run at 58e57828. Only `test_plugin_callers.py` changed since then, and `mutation-items.py` lists no item in it. I still mutation-checked that changed row; it is recorded after the table.

| item | break | alternative | failing line |
|---|---|---|---|
| tests/acceptance/test_merge.py:468 | M1: `refresh.py:61` `if other_pr and other_status not in RETIRED and tid in` -> `if False and tid in` | | tests/acceptance/test_merge.py:488 |
| tests/acceptance/test_merge.py:483 | M5: unconditional skip "graph row milestone is M1, not none" before the dependents loop (the base behavior) | the base behavior | tests/acceptance/test_merge.py:488 |
| tests/acceptance/test_merge.py:488 | M4: `tid in state.deps(...)` -> `tid in other_deps` (substring match) | substring instead of whole id | tests/acceptance/test_merge.py:488 |
| tests/acceptance/test_merge.py:490 | M7: `refresh.py:178` return prints `head` not `new` | | tests/acceptance/test_merge.py:490 |
| tests/acceptance/test_merge.py:491 | M8: `refresh.py:177` `write_head(project, pr, new)` -> `write_head(project, pr, head)` | | tests/acceptance/test_merge.py:491 |
| tests/acceptance/test_merge.py:493 | M9: skip message split over two lines | | tests/acceptance/test_merge.py:411 |
| tests/acceptance/test_merge.py:494 | M10: skip names this row (`tid`) not the dependent | | tests/acceptance/test_merge.py:494 |
| tests/acceptance/test_merge.py:495 | M11: a `gh("pr", "view", pr)` call before the skip | | tests/acceptance/test_merge.py:495 |
| tests/acceptance/test_merge.py:496 | M12: `write_head` before the skip | | tests/acceptance/test_merge.py:496 |
| claim tests/acceptance/test_merge.py:468 a milestone row is refreshed | M5 | the base behavior | tests/acceptance/test_merge.py:488 |
| claim tests/acceptance/test_merge.py:468 not when a live row with a pr depends on it | M1 | | tests/acceptance/test_merge.py:488 |
| claim tests/acceptance/test_merge.py:468 live (retired dependents do not block), integrated | `RETIRED` without "integrated" | | tests/acceptance/test_merge.py:488 |
| claim tests/acceptance/test_merge.py:468 live (retired dependents do not block), superseded | `RETIRED` without "superseded" | | tests/acceptance/test_merge.py:488 |
| claim tests/acceptance/test_merge.py:468 live (retired dependents do not block), discarded | `RETIRED` without "discarded" | | tests/acceptance/test_merge.py:488 |
| claim tests/acceptance/test_merge.py:468 with a pr | M3: `other_pr and` dropped from the condition | | tests/acceptance/test_merge.py:488 |

Changed fixture row (not a listed item): `tests/acceptance/test_plugin_callers.py:231` (refresh.py/graph). The break was `scripts/refresh.py:48` list columns `"pr", "status", "dependsOn"` -> `"pr", "milestone", "status"` (the base column list). The test failed at `tests/acceptance/test_plugin_callers.py:262` (the argv assertion) in both variants.

I ran this pass's break in scratch `mutate-eng-318` (created with `checkout.py scratch ... mutate-eng-318 <branch> <branch>`, then removed). The task checkout had nothing uncommitted to copy in. No provisioning was needed: stdlib only, no codegen. I reset the break with `git checkout -- scripts/refresh.py`, and `git diff --exit-code` was clean afterwards. `tree-record.py` on the task checkout gave an empty status listing and `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both before and after, so the two match.

## Build, lint, codegen

- codegen: not set.
- build: not set.
- lint (`commands.lint`, run via run-command.py): passed. This covers bash -n, py_compile, shellcheck, test_allow_coverage, test_load_budget and migration-check.

## Invariant check

Merging stays gated: upheld. This pass changes only a test fixture and adds no ready, merge, or PR-open call.

## Unverified assumptions added

None.

## Defects fixed in code this ticket changes

- tests/acceptance/test_plugin_callers.py, refresh.py/graph caller row: the stub still used the column list `graph_row` had before this ticket. Covered by that same test, which now passes in both variants.

## Out-of-scope findings

None.

## Verdict
verdict: needs_review
tip: db09b31716a7e95395e673a9a0f27d9b049dad86
