# Tech-lead report: batch ENG-294-ENG-294

Decision: no blockers, no untested hotspots. Opened one draft PR.

- https://github.com/NicholasKChoi/code-factory/pull/392, base main, new, head 624d2ec4d2d18df3deb99ea14d6093c4d8a43855

## Merge risk
**medium** - renames a script that `commands/manage.md` calls on every auto-upgrade (public CLI surface), but stays backward-compatible with the `.sh` behavior and a revert restores it; no `criticalPaths` symbol is touched.

## Review focus
- `scripts/upgrade-plan.py:46-57` - a wrong repo or project comparison lets an auto-upgrade run while another manager holds the repo - check the realpath and design-lane rules - pinned by `test_upgrade_plan.py`: test_design_lane_lock_of_this_project_trips_the_guard and test_a_project_dir_given_through_a_symlink_is_compared_by_realpath
- `scripts/upgrade-plan.py:60-66` - reading the head as bytes split on `\n` could miss an `unattended: no` marker and run a migration that needs the owner - check the five-line bound and decoding - pinned by `test_upgrade_plan.py`: test_the_marker_is_found_in_the_first_five_lines_of_any_migration_kind

## Reviewed
Commits 979b61a..624d2ec (2 commits), 9 files, +564/-100. I compared the .py with the base .sh line by line: callee order, exit mapping, guard, listing, the non-object JSON quirk (exit 1 in both) and the unreadable-file quirk (listed unchanged in both). I found no remaining `upgrade-plan.sh` reference except the tests that assert its absence and the model's `origin.path`.

## Notes
- Non-blocking: `commands/upgrade.md` and `commands/manage.md` edits are name-only.
- The stack is linear (origin/main is an ancestor of the head).

## Verdict
verdict: OPENED
pr: ENG-294 392 624d2ec4d2d18df3deb99ea14d6093c4d8a43855 new
