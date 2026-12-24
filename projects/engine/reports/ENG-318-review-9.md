# ENG-318 review 9 (delta, Rework 2)

Tip reviewed: db09b31716a7e95395e673a9a0f27d9b049dad86. Approved tip: 58e578280f4f8e5669c0a11751e6a45b1b1b5e54 (review-6).

## Delta
`git diff 58e57828..HEAD` is one hunk in `tests/acceptance/test_plugin_callers.py`. In the refresh.py/graph row, the stub stdout is now `ENG-1\t7\tin_review\tnone` and the expected argv is `[G, "list", "pr", "status", "dependsOn"]`. `scripts/refresh.py:48` `graph_row` calls `list pr status dependsOn`. It parses 4-cell rows, with `tid, _, status, _` as pr in column 2 and status in column 3. The fixture matches both. The expected result (`None`, no Skip) is unchanged. `refresh.py` is untouched, so the dependents rule is not weakened. The edit is allowed by Rework 2's Required fix ("or the test's fixture graph").

## Required fixes (Rework 2)
- Fixture graph fixed so the callee call exits 0 in both variants: pass. The implementer ran `test_plugin_callers.py` (3 tests OK, 2 subtest failures before the fix) and the whole acceptance suite (156/156 modules). I ran no tests.

## Checks
- `mutation-items.py check . origin/main` over implementer-3, 5 and 8: no findings. The hash is current.
- Test-file diff across the branch: the only test change since the approved tip is the fixture row above. No test was deleted or weakened.
- Lint: the change is a test fixture string edit, with no new lint surface. No UI change, so no inspection.
- Invariants: none newly touched.

## Blocking findings
None.

## Non-blocking notes
None.

## Coverage
Delta only, plus the whole-branch test-path diff and the mutation check.

## Verdict
verdict: APPROVE
tip: db09b31716a7e95395e673a9a0f27d9b049dad86
