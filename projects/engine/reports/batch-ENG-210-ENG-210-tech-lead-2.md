# Tech-lead report: batch ENG-210

Decision: no blockers, no untested hotspots. Opened draft PR.

- https://github.com/NicholasKChoi/code-factory/pull/295, base main, new, head 241dbd6fbf8a917e719af1ba90bd706c89444343

## Merge risk
**medium** - adds a migration that rewrites the index of every user's state repo on upgrade (index-only, files kept, and a revert of this PR does not undo an already-applied migration), and bumps `stateVersion`.

## Review focus
- `migrations/017-state-scratch-ignore.sh:36-42` - `ls-files --cached --ignored` untracks every tracked path any ignore rule matches, including owner rules, not only scratch - check it never touches a tracked ticket or report - pinned by `test_state_scratch_ignore_migration.py`: test_tracked_scratch_is_untracked_but_kept_on_disk_and_the_ticket_stays

Reviewed: origin/main...eng-210-state-scratch-files-ignored, 6 files, +177/-8 (migration 017, init-state.sh, common.md bullet, templates/REPO.md, two acceptance test files).

Notes (non-blocking): the migration untracks any tracked path matching any ignore rule (owner rules too), consistent with the ticket's wording. The common.md scratch bullet has one long line (style only).

## Verdict
verdict: OPENED
pr: ENG-210 295 241dbd6fbf8a917e719af1ba90bd706c89444343 new
