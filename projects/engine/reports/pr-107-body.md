## Summary
A manager pass now brings the repo's factory state up to the installed plugin by itself, instead of stopping for the owner to run `/code-factory:upgrade`. With `REPO.md` `upgrade.auto: true`, every mode except `status` takes its project lock first, then runs `scripts/upgrade-plan.sh` to learn which pending migrations may run with no owner present. It applies those migrations in order, commits the state, and pushes the state branch when `pushState` is set.

The auto-upgrade stops, and the old fallback (a handoff item or Needs you entry for `/code-factory:upgrade`) takes over, in these cases:
- a migration marked `unattended: no` is next;
- a migration exits 3 with `normal-shell:`, fails, or is denied;
- another project's manager on the same code repo holds a live lock (the repo guard);
- the plan script fails.

The fallback now names what stopped the run. A pass that holds the lock releases it before it stops on a required upgrade.

Migration `007-upgrade-auto.md` adds the `upgrade.auto` block to existing `REPO.md` files and keeps any value the owner already set. The template's `stateVersion` goes to 7. `allow.sh` gains rules for the two read-only scripts the pass calls.

Non-goals: no change to `/code-factory:upgrade` itself, and no unattended run of a migration that needs the owner or a normal shell.
Fixes #85

## Merge risk
**high** - a revert does not undo it: migration 007 rewrites `REPO.md` and raises `stateVersion` in every repo it reaches, and a manager pass now changes and pushes repo-wide state with no owner present.

## Review focus
- [`scripts/upgrade-plan.sh:26-68`](https://github.com/NicholasKChoi/code-factory/pull/107/files#diff-bd6cb6b3bb2df3dd15a4d6c7e0455460d8a81bc6f4ca0a27c0c41b225da0ad21R26-R68) - a wrong repo guard or stop rule makes one project's pass migrate shared state while another project's manager on the same repo is live, or run an `unattended: no` migration with no owner present - check the guard compares the lock's `repo` with the resolved code repo and skips only this project's own lock, that a failed `lock.sh status` is an error and not a clear guard, and that listing stops at the first `unattended: no` - pinned by [`tests/acceptance/test_upgrade_plan.py`: test_stops_at_the_first_unattended_no_and_lists_nothing_after_it, test_same_repo_lock_of_another_project_trips_the_guard, test_own_lock_other_repo_lock_and_lapsed_lease_leave_the_guard_clear, test_failed_lock_status_is_an_error_not_a_clear_guard](https://github.com/NicholasKChoi/code-factory/pull/107/files#diff-91b61da9df54b478c14bea9fc81acb7a78dcc53df381570ce56ca8ff9b584814R69-R162)
- [`templates/REPO.md:9-14`](https://github.com/NicholasKChoi/code-factory/pull/107/files#diff-1c2a7108a184707c84a3680f6b64eb58afc172668bed7615fd3d298eba77644dR9-R14) with [`migrations/007-upgrade-auto.md:1-2`](https://github.com/NicholasKChoi/code-factory/pull/107/files#diff-6146b47725532b17519007ab1fe9cf50f8728970f0a1395491b0e5b4968b038fR1-R2) - a misplaced header makes 007 a required or owner-only step for every existing repo, or a `stateVersion` out of step with the migration number skips it - check that both headers sit in the first five lines and that the template version equals the migration number - pinned by [`tests/acceptance/test_upgrade_auto_migration.py`: test_listed_as_optional_one_version_below, test_headers_in_first_five_lines](https://github.com/NicholasKChoi/code-factory/pull/107/files#diff-435aa13e580576c5458e8ffa305ee5ed74d8071c23f307790245630fb7ac3127R19-R35)

## Reviewer guide
Reviewable change: +179/-23 LoC (excluded: acceptance tests, CHANGELOG)
- [`commands/manage.md`](https://github.com/NicholasKChoi/code-factory/pull/107/files#diff-4840ad7e18ecc310c0c737fea8fad3df576a8d9cc5c95c460fcd74afc64d3264) - Load state gains the auto-upgrade:
  - the lock is taken early, under the mode's own name;
  - the pass acts only on the plan's exit code and lines;
  - after the run, `state-version.sh` is run again, and the fallback decides from that re-run, never from the plan;
  - the lock is released before a required-upgrade stop.

  `next` and the Handoffs text are adjusted to match. Verify that no path runs a migration before the lock is held.
- [`scripts/upgrade-plan.sh`](https://github.com/NicholasKChoi/code-factory/pull/107/files#diff-bd6cb6b3bb2df3dd15a4d6c7e0455460d8a81bc6f4ca0a27c0c41b225da0ad21) - new read-only planner: the repo guard (exit 4), errors (exit 2), and the `unattended: no` stop line. It runs no migration.
- [`migrations/007-upgrade-auto.md`](https://github.com/NicholasKChoi/code-factory/pull/107/files#diff-6146b47725532b17519007ab1fe9cf50f8728970f0a1395491b0e5b4968b038f) and [`templates/REPO.md`](https://github.com/NicholasKChoi/code-factory/pull/107/files#diff-1c2a7108a184707c84a3680f6b64eb58afc172668bed7615fd3d298eba77644d) - the new `upgrade.auto` field (default true) and `stateVersion: 7`. The migration keeps an existing `auto` value.
- [`commands/upgrade.md`](https://github.com/NicholasKChoi/code-factory/pull/107/files#diff-754ddfa1eb62da3403ff956ea4747ac12e16af51e9c7a913e6b3ce5b27fb223c) - documents the `unattended:` header for migration authors. A missing header means the migration may run unattended.
- [`scripts/allow.sh`](https://github.com/NicholasKChoi/code-factory/pull/107/files#diff-3bb3a9542c600ed48ac06743f8d667e07a8589f1eac11f8390a0c97cc4933615) - always-allowed rules for `state-version.sh` and `upgrade-plan.sh`. Both are read-only.
- [`README.md`](https://github.com/NicholasKChoi/code-factory/pull/107/files#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) and [`docs/guide.md`](https://github.com/NicholasKChoi/code-factory/pull/107/files#diff-07fdd026b11c494c3b62c97f764f6939803c453389ebefd6b05e6f187d44859a) - owner-facing description of when the upgrade runs by itself.

## Invariants and scope
- No PR is opened, marked ready, or merged by any new step.
- The new `REPO.md` field ships with its migration and a `stateVersion` bump.
- Plugin files are referenced only as `${CLAUDE_PLUGIN_ROOT}/...`.
- `/code-factory:upgrade`'s own steps and the existing migrations are unchanged.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

<!-- cf-stack -->
### Stack

Merge bottom-up (this PR marked `->`):

- -> #107
