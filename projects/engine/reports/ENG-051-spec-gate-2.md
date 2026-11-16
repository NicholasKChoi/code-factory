# ENG-051 spec gate 2

Verdict: NEEDS_SPEC

Read at origin/main. Re-spec 1 closed the two owner questions (007 value, missing header meaning). It did not touch the five gaps from gate 1 (`ENG-051-spec-gate-1.md`); each is still present in the ticket text and still makes an implementer guess. No owner-only gaps remain.

## Gaps

1. Scope 1 / Diagram, lock rule - "takes the lock first (every mode except `status`)" - `next` has no mode until it picks (manage.md Mode: `next` step 3 takes the lock under the chosen mode's name; "no active milestone" takes no lock), and the New project path has no `$PROJECT_DIR` to lock. The version check also runs before all of these. The implementer must guess the lock mode name for `next` and what a new-project pass does at exit 1. Fix: state the rule: `drive` and `run`/`babysit` etc. acquire under their own name before the upgrade; `next` acquires under `next` (or the pick re-acquires under the chosen mode, which is fine); New project and a `next` that ends with no lock fall back to today's behavior (no auto-upgrade).

2. Scope 1 / Context, cross-project lock - the manager lock is per project but migrations rewrite repo-wide state (`REPO.md`, state dir layout). `commands/upgrade.md` step 1 refuses on any live lock whose `repo` is this repo; the auto-upgrade has no such guard, so a second project's manager can run on half-migrated state. Fix: require `lock.sh status` to show no other live lock with the same `repo`; otherwise skip the auto-upgrade, fall back to today's behavior, and name the holder in the handoff or Needs you. Add a criterion for it.

3. Scope 1 vs `commands/upgrade.md` step 3 - the ticket says to stage "by explicit paths or `git add -u`", while step 3 (stated as the single description) uses `git -C "$FACTORY_DIR" add -A`. `-u` misses files a migration creates. Fix: one rule in both files. Step 3 owns the commit and manage.md points at it (the dotfile `-A` problem is the code repo's, not the state dir's), or name how new files are staged.

4. Scope 7 / criterion tests - `tests/acceptance/test_task_clones_migration.py::test_template_version_is_the_highest_migration_and_state_version_agrees` already checks the template version against the highest migration, so the new case duplicates it. "reporting it pending at version 6" pins a number that goes stale. Fix: the new case asserts that `state-version.sh` on a state at the version before 007 lists the 007 file as `optional`, and that 007's first five lines carry `required: no` and `unattended: yes`. Drop the duplicate template check. Also state the idempotency/keeps-owner-value criterion's check (a by-hand-followed `.md` has no test), e.g. reviewer reads 007's text.

5. Invariants field - the ticket edits `commands/**`, which `Plugin paths stay portable` guards (new text carries `${CLAUDE_PLUGIN_ROOT}`). Add it to the field.

## Notes

- Risk `high` is right; Unverified assumptions `none` fine; no open ticket removes this code.
- Type Chore, but a drive now changes state unattended; consider Feature.
- Migration 005 (`allow.sh` writes permission rules into the code repo's settings when the owner had allowed scripts) now runs unattended under auto. The ticket accepts this via "001-006 unchanged", but the handoff should still surface its `cleanup:` lines (Scope 2 covers this).
- Doc grep targets on main: README.md:77, docs/guide.md:57, :73, :106, :119, :132, :143, commands/init.md:24 and :29, manage.md lines 26-30, 252, 502, 525-528, 728, 769-770. Lines 252, 502, 525-528 and 769-770 also name `/code-factory:upgrade` and need a consistency check after auto-upgrade; Scope 5 lists only the Handoffs list.
- Scope 1 "`stateVersion` stays at the last migration applied" and a failed/exit-3 migration leaves the state dir uncommitted partial output; fine as long as the commit of what applied is stated (it is).
