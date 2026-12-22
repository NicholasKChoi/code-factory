# Tech-lead report: batch ENG-297-ENG-300

Decision: no blockers, no untested hotspots. Opened two draft PRs. The two branches are independent (both
based on f04bd5d, neither an ancestor of the other) and each targets `main`, so they are standalone PRs,
not a stack. Each diff against `main` holds only its own task.

## PRs
- https://github.com/NicholasKChoi/code-factory/pull/377 (base main), new, head 05d47c6ca0e2d227b1f148c7c79b38849f5afe31 (eng-297-port-migration-check)
  - Merge risk: **medium** - changes a CI step and adds a failure rule on a public check; backward-compatible (the last `.sh` migration is 019) and a revert undoes it.
  - Review focus: `scripts/migration-check.py:33-34` - the new `.sh` above 019 rule; pinned by `test_migration_check.py`: test_019_sh_passes_as_the_boundary_and_is_not_read_as_octal.
- https://github.com/NicholasKChoi/code-factory/pull/378 (base main), new, head 72c6dc6132a5669e8bb2db2a110deb3dc866b934 (eng-300-port-simplify-proof)
  - Merge risk: **medium** - the batch gate calls this script to decide pass, relaunch, or stop; behavior is meant to be identical and a revert undoes it.
  - Review focus: `scripts/simplify-proof.py:96-115` - the missing/rerun/rebase decision; pinned by `test_simplify_proof.py`: test_with_several_missing_members_the_range_starts_at_the_lowest_and_reruns_each_missing.

## Reviewed
`origin/main...eng-297-port-migration-check` (8 files, +381/-52) and `origin/main...eng-300-port-simplify-proof` (8 files, +376/-112); the full tech-lead diffs of both batch members.

## Notes
- ENG-297 "On merge": REPO.md `commands.lint` still runs `bash scripts/migration-check.sh`, which this PR deletes. The manager must change it to `python3 scripts/migration-check.py` after merge, or local lint fails. The ticket records this step.
- ENG-297 and ENG-300 both edit `commands/upgrade.md` in different hunks; no textual conflict seen.
- `main` has moved one commit (merge.py port) since both branches were cut; the manager may need to refresh `origin.commit` in the model JSONs if a rebase is done.

## Verdict
verdict: OPENED
pr: ENG-297 377 05d47c6ca0e2d227b1f148c7c79b38849f5afe31 new
pr: ENG-300 378 72c6dc6132a5669e8bb2db2a110deb3dc866b934 new
