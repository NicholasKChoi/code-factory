# ENG-185 spec gate 4

ticket-lint printed no errors or warnings. I read `origin/main`.

## Checks

- Scope is grounded. `scripts/pr.sh` has `create`, `pr_title` and the header's exit-2 list. `tests/acceptance/test_pr.py` has `CreateTest` and `PrCase`. `PrCase.graph` comes from `MergeMessageCase.graph` and gives every row branch cell `b`. The existing create tests pass base `main`, so they do not collide with the new check. `agents/tech-lead.md` step 4 and the `docs/guide.md` `PR` row exist.
- Criteria are testable. Criterion 1 asserts exit 2, the refused base name on stderr, and no `gh` call. Criteria 2 and 3 cover the passing side and the mixed batch. Criterion 5 is prose only, so a reviewer may confirm it.
- No open questions. Contracts and dependencies do not apply. The 30 LOC estimate is under the size limit.
- The risk of `standard` is right: no strongModelTriggers or criticalPaths apply, and the change adds a stricter refusal in a script.
- Invariants: the three named entries exist and the criteria do not contradict them.
- Docs: `tech-lead.md` step 4, `manage.md` Batch gate and the `docs/guide.md` `PR` row are all in Scope.
- Item 17: Scope adds no exception to a rule stated elsewhere.
- Item 13: the Bug type fits.

## Notes

- Existing graph rows share branch cell `b`, and `graph()` takes no branch argument. Criteria 1 and 3 need rows with distinct branch cells. The implementer will have to extend the shared `MergeMessageCase.graph` helper compatibly or write the rows in the test.
- `tech-lead.md` step 4 currently says "on exit 1 report its `failed:` line". The edit should keep exit 1 and exit 2 consistent in that sentence.

## Verdict
verdict: READY
