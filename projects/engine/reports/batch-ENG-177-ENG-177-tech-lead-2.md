# Tech-lead report, batch ENG-177-ENG-177

Decision: no blockers, no untested hotspots. Draft PR opened.

## PRs
- https://github.com/NicholasKChoi/code-factory/pull/257, base main, new, head 70d08151970fc6a0000848254f138bec40279ce1

### Merge risk
**medium** - changes a public surface (the CI workflow and its job names, `acceptance` now reports one check per shard); a revert fully undoes it and nothing is persisted.

### Review focus
- `.github/workflows/ci.yml:8-10` - a wrong group key or cancel expression cancels or serializes a `main` run - check the group falls back to `github.run_id` off pull requests and `cancel-in-progress` is false for `push` - pinned by `tests/acceptance/test_ci_shard.py`: test_concurrency_cancels_only_superseded_pull_requests (text check only; live behavior is under Preview checks)
- `.github/workflows/ci.yml:41-45` - a shard that lists no module, or wrong index/total, silently skips acceptance files - check each shard runs its own modules - pinned by `tests/acceptance/test_ci_shard.py`: test_shards_cover_every_module_once_for_every_count

## Reviewed
`origin/main...eng-177-cut-ci-time` (tip 70d0815): `.github/workflows/ci.yml`, `scripts/ci-shard.py`, `tests/acceptance/test_ci_shard.py`; +241/-2 total (about +69/-2 excluding tests).

## Notes (non-blocking)
- The manager's prompt gave tip 2b7e41a; the branch tip is 70d0815 (two rework commits, matching the implementer-9 and review-10 reports). I pushed 70d0815.
- The `acceptance` matrix job now reports checks like `acceptance (1)`..`(6)`. If branch protection requires the old combined check, it must be updated; that is out of scope per the ticket.
- Live cancellation and shard-duration criteria (7, 8) remain to be confirmed on the PR's runs.
- REPO.md "## CI behavior" update is the ticket's On merge item.

## Verdict
verdict: OPENED
pr: ENG-177 257 70d08151970fc6a0000848254f138bec40279ce1 new
