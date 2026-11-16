# Tech-lead gate: batch ENG-051-ENG-051

## Decision

**NEEDS_SPEC - no PRs opened.** No blockers. There is one untested hotspot on a `high` merge-risk path. Nothing was pushed. Branch `eng-051-auto-upgrade-state-in-manager-pass` stays local at be09722db71780aa0021bca2ff122b7a5f67d0f2.

## Untested hotspots

- ENG-051 - `commands/manage.md:32-41` (Load state, Auto-upgrade steps 1-3: the lock, the repo guard, and the unattended stop rule).
  - **How it could break:** this prose alone decides two things before a headless manager rewrites repo-wide state (`$FACTORY_DIR/REPO.md`, the state dir layout, every project's files) with nobody watching:
    - which pending migrations may run unattended;
    - whether another project's manager on the same repo is live.
  - **Failure 1:** a pass misreads the guard. Examples: it compares `project` instead of `repo`, counts its own lock, or skips `status` because the acquire printed ACQUIRED. It then migrates under another project's running manager. That manager rewrites `REPO.md` or its `checkpoint.json` from its in-memory copy and drops the migration's change, while `stateVersion` already says the migration was applied. Later passes then never reapply it. This is the lost write that `commands/upgrade.md` step 1 exists to prevent.
  - **Failure 2:** a pass misreads the stop rule. Examples: it reads `unattended:` beyond the first five lines, treats `unattended: no` as advisory, or goes on after an exit 3. It then runs an owner-interactive migration under `claude -p` and invents the owner's answer, or runs later migrations past a gap.
  - **Why no test catches it:** the text is correct today; review 1 traced it. But it is prose in a command prompt. `tests/acceptance/test_upgrade_auto_migration.py` pins only 007's headers and its `optional` listing. Nothing fails if a later edit, or a manager misreading it, brings either defect in. This matches the ENG-049 precedent, where a prose-only decision on a `high` path went back for a script plus tests.
  - **Test case to add:** the spec would move the mechanical half of this decision into a script the pass calls. This needs a re-spec, because the ticket's Out of scope currently excludes changing `state-version.sh` output. For example, `scripts/upgrade-plan.sh <FACTORY_DIR> <PROJECT_DIR>`:
    - It prints the pending migrations that may run unattended, in order, up to the first `unattended: no`. It prints the one it stops before as `stop <file>`.
    - It exits 4 and prints the holder's project, mode, and phase when another project holds a live lock on the same repo.
    - manage.md then runs exactly the listed files per `upgrade.md` step 2. Exit 3 and other nonzero exits stay at run time.

    Cases go in `tests/acceptance/test_upgrade_plan.py` on `fixture.py`, with a temp migrations dir (or a `stateVersion` below the fixture migrations) and lock files under a temp `XDG_STATE_HOME`:
    1. **Stop at `unattended: no`.** Pending A (no `unattended:` line), B (`unattended: no`), and C (`unattended: yes`). Expect: A listed, `stop B`, and C not listed. Catches running past an `unattended: no` migration, or treating a missing header as unsafe.
    2. **Header outside the first five lines.** A pending migration has `unattended: no` on line 7 only. Expect: listed as runnable, the same five-line rule `state-version.sh` applies to `required:`. Catches a header rule that disagrees with the `required:` rule.
    3. **Guard fires.** A live lock for another project whose `repo` equals this project's repo. Expect: exit 4, the holder's project, mode, and phase printed, and no migration listed. Catches a guard that misses a same-repo manager.
    4. **Guard ignores the rest.** Live locks for this same project, for another project on a different repo, and a lapsed-lease lock on the same repo. Expect: exit 0 with the runnable list. Catches a guard that counts its own lock or a dead lease and so starves every auto-upgrade.

  If the owner decides a prose-only path is acceptable here, a human can waive this hotspot. The tech-lead then opens the PR at merge risk `high` with this entry under Review focus, marked unpinned.

## Merge risk (what the PR would carry)

**high** - a revert does not undo it, and it adds an unattended path that rewrites shared state:
- **Migration 007 consumes migration number 7.** It writes `upgrade.auto` into every existing repo's `REPO.md` and raises its `stateVersion` to 7. After a revert, those repos stay at 7, and a later migration reusing 007 is skipped on them.
- **Managers run migrations unattended.** Every lock-holding manager pass then runs migrations unattended on repo-wide state, and commits and pushes the state branch with no owner present.

Review focus entries this PR would carry:
- `commands/manage.md:32-41` - the hotspot above (unpinned).
- `templates/REPO.md:9-14` with `migrations/007-upgrade-auto.md:1-2` - a wrong header (`required: yes`) would block every existing repo's manager until a manual upgrade, and a template version out of step with the highest migration skips or repeats one. Pinned by `tests/acceptance/test_upgrade_auto_migration.py` (`test_headers_in_first_five_lines`, `test_listed_as_optional_one_version_below`) and `tests/acceptance/test_task_clones_migration.py` (`test_template_version_is_the_highest_migration_and_state_version_agrees`).

## Blockers

None.

- **Invariants:**
  - **State upgrades are never skipped** holds: migration 007 ships with the template `stateVersion` at 7, and the new `upgrade.auto` field has a migration.
  - **Rules agree across agents** holds. upgrade.md's header, step 1's refusal, and manage.md's Load state, Manager lock, `next` step 3, the "No active milestone" release, and the Handoffs list all agree on lock timing and on who runs upgrades. A grep of agents/, pipelines/, scripts/, bot/, hooks/, references/, and init.md found no stale "a drive never upgrades" statement. No script parses `blocked: state upgrade required`.
  - **Merging stays gated**: no gh PR calls were added.
  - **Plugin paths stay portable** holds (`${CLAUDE_PLUGIN_ROOT}/commands/upgrade.md`, `${CLAUDE_PLUGIN_ROOT}/templates/REPO.md`).
- **Open questions:** none answered unilaterally. PROJECT.md Open questions is "None yet". The 007 default (`auto: true`) and the missing-header rule are owner decisions recorded in Re-spec 1.
- **Security:** no secrets or permission changes. Migrations run are plugin files, the same trust level as `/code-factory:upgrade`.
- **criticalPaths:** none touched (lock.sh, migrate-state.sh, checkout.sh, and bot/sync.py are unchanged).

## Reviewed

- Range: `b1028c1` (merge-base with origin/main)..`be09722`, 2 commits (1034472, be09722).
- Files: 8, +135/-22.
  - `commands/manage.md` +41/-12
  - `commands/upgrade.md` +12/-2
  - `docs/guide.md` +11/-6
  - `README.md` +3/-1
  - `templates/REPO.md` +4/-1
  - `migrations/007-upgrade-auto.md` +15
  - `CHANGELOG.md` +10
  - `tests/acceptance/test_upgrade_auto_migration.py` +39
- Reviewable hand-written change: about +86/-22, excluding the CHANGELOG and the test.
- Read: the whole diff; upgrade.md at the tip; `scripts/state-version.sh`; the `scripts/lock.sh` header; migration 002-007 headers; the ticket with Re-spec 1-3; review 1.

## Non-blocking notes

1. **Concurrent optional upgrade.** When the repo guard sends project B to the fallback while project A is mid-auto-upgrade, and only `optional` migrations are left, B "goes on" with its mode while A rewrites repo-wide state (manage.md:48-53). The same window existed with a manual `/code-factory:upgrade`, but auto-upgrades make it routine after each plugin update. A wider guard, where B waits or skips state reads, could be part of the re-spec.
2. **Two drive loops on one repo.** With two projects of one repo both under drive loops, each loop holds its lock for its whole run. Each pass's repo guard then sees the other, so the auto-upgrade never runs. It fails safe, but the owner gets a perpetual handoff or nag.
3. **First manual run still needed.** Existing repos need one manual `/code-factory:upgrade` (or a hand edit) before `upgrade.auto` exists, because 007 is what adds it. README states this. The ticket's "right away" holds only after that run.
4. **Ticket type.** The ticket is typed Chore but changes owner-visible drive behavior, as review 1 and the ticket note.
