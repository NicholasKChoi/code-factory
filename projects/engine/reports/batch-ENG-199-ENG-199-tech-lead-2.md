# Tech-lead gate: batch ENG-199

Decision: no blockers, no untested hotspots. Opened one draft PR.

- https://github.com/NicholasKChoi/code-factory/pull/273 (base main), new, head 168db43b0604bfcd2e8180d671ea8e4a5da87447

## Merge risk
**medium** - adds a config field to `REPO.md` (public surface, backward compatible, migration included) and a new allow rule; no `criticalPaths` symbol is touched and a revert undoes it.

## Review focus
- `scripts/ticket-deps.py:108-130` - a wrong reachability check could add a dependency cycle or a redundant edge that blocks a task forever - check that both `reaches` directions are tested and that added ids feed later rows - pinned by `tests/acceptance/test_ticket_deps.py`: test_a_row_that_already_depends_on_the_ticket_is_not_added

## Reviewed
`origin/main...eng-199-ticket-stage-file-overlap-depends-on` (4 commits), 13 files, +498/-15 (+231/-13 excluding tests). Invariants checked: rules agree across agents (pipelines, docs, upgrade, init updated), state upgrades (migration 013 and stateVersion 13 present), merging stays gated (script only reads via `gh pr view`), plugin paths portable.

## Notes
- A PR over 100 files may return a truncated `gh` file list (listed as a Preview check).
- The factory's own `hubFiles` is set through the ticket's On merge, not in this diff.

## Verdict
verdict: OPENED
pr: ENG-199 273 168db43b0604bfcd2e8180d671ea8e4a5da87447 new
