# ENG-177 spec gate 4

ticket-lint with `--spec` at `origin/main` exits 0 with no errors or warnings. I read `origin/main:.github/workflows/ci.yml` and `tests/acceptance/fixture.py`. I also grepped `origin/main` for `ci.yml` and `ci-shard`. The previous gap list was spec-gate-2.

## Checks that pass

- Previous gaps: all four are closed. The shard count lives only in the matrix list, and a stdlib text test checks it. A concurrency text test exists. The timing criterion is now the slowest shard against the base serial step. REPO.md CI behavior is under `On merge`.
- Grounded scope: `ci.yml` has a single `check` job with the steps the ticket describes. The two new files are marked new. The `scripts/*.py` and `tests/acceptance/*.py` py_compile glob already covers them.
- Testable criteria: the shard script, the workflow text properties, and the module-name validity are all test-checkable. The live cancel and timing criteria are measured and recorded. No criterion pins a count or a list. No existing test reads `ci.yml`.
- Risk: `standard` is right. No `criticalPaths` symbol is touched.
- Invariants: "Merging stays gated" is listed, and no criterion contradicts it.
- Chore type: the change alters CI structure only, with no rendered output and no assertion edit.
- Unverified assumptions: they cover the concurrency, job-index and job-total, and per-shard check behavior.
- On merge: the field is a single well-formed item.
- Item 17: the ticket adds no exception against a rule stated elsewhere.

## Notes

- Criterion 4: the test should run a module other than `test_ci_shard` itself, to avoid recursion.
- The new matrix checks (`<job> (0)`, ...) gate merges only if branch protection requires them. The ticket puts branch protection out of scope.

## Verdict
verdict: READY
