# Tech-lead report: batch ENG-227-ENG-227

Decision: no blockers, no untested hotspots. Opened the draft PR.

- https://github.com/NicholasKChoi/code-factory/pull/327 (base main) - new - head 3a6a0654b72e4e2b3cab8a22392fb5f576ad6930

## Merge risk
**medium** - adds a subcommand to the `drive-end.py` CLI and changes the hook's footer behavior; backward-compatible, a revert undoes it, no `criticalPaths` symbol is touched.

## Review focus
- `scripts/drive-end.py:203-211` - a wrong newest-log pick or a lock call that is skipped would claim a stop for a project that is running or was handed off - check only the last `drive-*.md` by name decides and a live lock of any owner hides the part - pinned by `tests/acceptance/test_drive_end.py`: test_only_the_newest_log_decides, test_a_live_lock_of_any_owner_hides_the_stopped_part, test_a_failing_lock_call_leaves_that_project_out_only

## Reviewed
Commit range origin/main..3a6a065 (3 commits), 4 files: docs/guide.md, hooks/register.ts, scripts/drive-end.py, tests/acceptance/test_drive_end.py; +288/-22. Checked invariants (no gh calls, read-only boards, no absolute plugin paths), irreversibility (none), security (none), concurrency (read-only, bounded 5 s hook call), contract (additive subcommand; the hook's failed `lock.sh status` now keeps the resting label).

## Notes
- The hook change (hooks/register.ts) has no TypeScript test; the ticket accepts that, with the label logic tested in the script. Failure paths in the hook fall back to the resting label.
- The footer spawns python and `lock.sh status` per project on every poll with no manager running; cost grows with project count. Non-blocking.

## Verdict
verdict: OPENED
pr: ENG-227 327 3a6a0654b72e4e2b3cab8a22392fb5f576ad6930 new
