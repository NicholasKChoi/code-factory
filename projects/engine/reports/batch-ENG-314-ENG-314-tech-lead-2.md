# Tech-lead report: batch ENG-314-ENG-314

Decision: no blockers, no untested hotspots. Opened the draft PR.

PR (new): https://github.com/NicholasKChoi/code-factory/pull/396, base `main`, head b49313ed3e9872380e2004f34eaa240ad2dc6af4

## Merge risk
**low** - a revert undoes it, no `criticalPaths` symbol is touched, the script change only adds a rejection ahead of existing argument checks, and tests pin it.

## Review focus
No hotspots: a two-line argument check pinned by the `UsageTest` rows and the model transition, and a test-only model-format key pinned by the `BAD_MODELS` rows and the generated-tests case.

## Reviewed
Commits 6ecb3ff7 and b49313ed over `origin/main`, 6 files, +50/-4: `scripts/stale-body.py`, `tests/acceptance/modelcheck.py`, `models/stale-body.json`, `test_stale_body.py`, `test_stale_body_model.py`, `test_modelcheck.py`. Stack check passes (the branch is a single task on top of main). No invariant, irreversibility, security, or concurrency issues. The `.sh` and `.py` behavior difference is deliberate and handled by the `py`-only `impls` marker.

## Notes
Prior tech-lead report number 1 did not exist for this id; used 2 as instructed.

## Verdict
verdict: OPENED
pr: ENG-314 396 b49313ed3e9872380e2004f34eaa240ad2dc6af4 new
