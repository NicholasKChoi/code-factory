# Tech-lead gate: batch ENG-051-ENG-061 (rerun without ENG-060)

## Decision

**PRs opened.** There are no blockers and no untested hotspots. Both branches were pushed with a plain fast-forward push, as new branches. Each has a draft PR against `main`.

Both tasks are standalone and independent, so they are listed in batch order:

- ENG-051: https://github.com/NicholasKChoi/code-factory/pull/107
  - base `main`, `new`, head `7056786db67f6cf7f8bd5fdb9d71dd31d1a72afb`
- ENG-061: https://github.com/NicholasKChoi/code-factory/pull/108
  - base `main`, `new`, head `7286848b3f9b8f4072ae1f6145c7fba85083595a`

Both PRs are confirmed draft, with the heads above.

### PR #107 (ENG-051)

The Merge risk and Review focus sections below are copied verbatim from the PR body. The full body is in `reports/pr-107-body.md`.

## Merge risk
**high** - a revert does not undo it: migration 007 rewrites `REPO.md` and raises `stateVersion` in every repo it reaches, and a manager pass now changes and pushes repo-wide state with no owner present.

## Review focus
- [`scripts/upgrade-plan.sh:26-68`](https://github.com/NicholasKChoi/code-factory/pull/107/files#diff-bd6cb6b3bb2df3dd15a4d6c7e0455460d8a81bc6f4ca0a27c0c41b225da0ad21R26-R68) - a wrong repo guard or stop rule makes one project's pass migrate shared state while another project's manager on the same repo is live, or run an `unattended: no` migration with no owner present - check the guard compares the lock's `repo` with the resolved code repo and skips only this project's own lock, that a failed `lock.sh status` is an error and not a clear guard, and that listing stops at the first `unattended: no` - pinned by [`tests/acceptance/test_upgrade_plan.py`: test_stops_at_the_first_unattended_no_and_lists_nothing_after_it, test_same_repo_lock_of_another_project_trips_the_guard, test_own_lock_other_repo_lock_and_lapsed_lease_leave_the_guard_clear, test_failed_lock_status_is_an_error_not_a_clear_guard](https://github.com/NicholasKChoi/code-factory/pull/107/files#diff-91b61da9df54b478c14bea9fc81acb7a78dcc53df381570ce56ca8ff9b584814R69-R162)
- [`templates/REPO.md:9-14`](https://github.com/NicholasKChoi/code-factory/pull/107/files#diff-1c2a7108a184707c84a3680f6b64eb58afc172668bed7615fd3d298eba77644dR9-R14) with [`migrations/007-upgrade-auto.md:1-2`](https://github.com/NicholasKChoi/code-factory/pull/107/files#diff-6146b47725532b17519007ab1fe9cf50f8728970f0a1395491b0e5b4968b038fR1-R2) - a misplaced header makes 007 a required or owner-only step for every existing repo, or a `stateVersion` out of step with the migration number skips it - check that both headers sit in the first five lines and that the template version equals the migration number - pinned by [`tests/acceptance/test_upgrade_auto_migration.py`: test_listed_as_optional_one_version_below, test_headers_in_first_five_lines](https://github.com/NicholasKChoi/code-factory/pull/107/files#diff-435aa13e580576c5458e8ffa305ee5ed74d8071c23f307790245630fb7ac3127R19-R35)

The body also carries `Fixes #85`. ENG-051 is the only ticket in `tickets/` whose Source names `GitHub issue #85`. It has no Preview checks section, because the ticket's Unverified assumptions are none.

### PR #108 (ENG-061)

The Merge risk and Review focus sections below are copied verbatim from the PR body. The full body is in `reports/pr-108-body.md`.

## Merge risk
**low** - test-only: a revert fully undoes it, it touches no public surface, and it pins existing behavior.

## Review focus
No hotspots: the change adds test assertions only, and production code is unchanged.

The body has no issue line, because its Source is a BACKLOG item. It has no Preview checks section.

## Reviewed

The tips match the earlier tech-lead-1 review, so this run reused that read. It also re-read the diffs and the pinning tests.

- **Base:** `origin/main` `ba7f9db`, the merge-base of both branches.
- **ENG-051:** `ba7f9db..7056786`, 3 commits.
  - 11 files, +417/-23.
  - Reviewable change is +179/-23, excluding tests and CHANGELOG.
  - Files: `commands/manage.md`, `commands/upgrade.md`, `docs/guide.md`, `README.md`, `templates/REPO.md`, `migrations/007-upgrade-auto.md`, `scripts/upgrade-plan.sh`, `scripts/allow.sh`, `tests/acceptance/test_upgrade_plan.py`, `tests/acceptance/test_upgrade_auto_migration.py`, `CHANGELOG.md`.
- **ENG-061:** `ba7f9db..7286848`, 1 commit, `tests/acceptance/test_checks_evidence.py` +14.
- **Collision check:**
  - `origin/main` has migrations 001-006 only, so 007 is free.
  - The only other open PR is #97 (ENG-050). It touches no migration and does not touch `templates/REPO.md`.
  - #97 does edit `commands/manage.md`, so whichever of #97 and #107 merges second may need a rebase.

## Invariants

- **State upgrades are never skipped:** holds. The new `upgrade.auto` field ships with migration 007 and template `stateVersion: 7`.
- **Merging stays gated:** holds. Neither branch adds a gh PR create, ready, or merge call.
- **Plugin paths stay portable:** holds.
- **Security:** `allow.sh` adds rules for two read-only scripts only. No secrets.
- **Open questions:** PROJECT.md has none.

## Non-blocking notes

1. ENG-051: a lock file without a `repo` field never trips the repo guard. Only lock files written by an older `lock.sh` lack the field, so this fail-open case is limited to stale locks.
2. ENG-051: when the guard sends a project to the fallback with only `optional` migrations left, that project carries on while another project on the repo auto-upgrades the shared state. This is unchanged from the earlier review.
3. ENG-060 was not reviewed in this run. Its blocker from tech-lead-1 still stands and waits on the owner.

## Cleanup

Scratch `worktrees/tech-lead-ENG-051-ENG-061` is removed after this report is written. The result of the remove is in the returned summary.
