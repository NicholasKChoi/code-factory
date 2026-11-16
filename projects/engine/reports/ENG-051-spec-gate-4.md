# ENG-051 spec gate 4

Verdict: READY

Read at origin/main (after `git fetch origin`): commands/manage.md, commands/upgrade.md, scripts/lock.sh, templates/REPO.md, migrations/, and a grep of scripts, agents, pipelines, and commands for `state-version` and `state upgrade required`. Type Chore with Milestone none is not flagged, as instructed.

## Gaps

none

## Re-spec 3 change verified

- Gate 3's one gap is closed. Scope 1 now has the "Release on a required stop" rule, criterion 8 checks it, and the diagram has the C2 to L (lock.sh release) to X edge.
- `lock.sh release` matches the ticket's claim. It removes this session's lock, and under `CODE_FACTORY_DRIVE_PASS=1` for a lock it holds, it prints `RELEASED (kept by the drive loop)` and leaves the lock alone. manage.md therefore needs no drive-loop rule of its own.
- `commands/upgrade.md` step 1 does refuse under a live manager lock on this repo, which is why the release is needed. Criterion 8 has an observable outcome: `lock.sh status` shows no lock for the project.
- The release covers the migration stop, the repo-guard skip, and the exit 3 stop. The optional-only fallback goes on holding the lock, which is right because the pass continues.

## Other checks, unchanged since gate 3

- Grounded scope: Load state, Manager lock, Mode: next ("No active milestone: take no lock"), Commits read-only note, Legacy handoff paragraph, and the drive Handoffs list ("a required upgrade found while loading state") exist in manage.md. upgrade.md has the quoted header sentence, the step 1 refusal, steps 2 and 3 (`add -A`), and Writing a migration. `templates/REPO.md` has `stateVersion: 6` and `pushState`. Migrations 001 to 006 exist and 007 is new.
- Only manage.md, upgrade.md, and init.md read `state-version.sh` exit codes. No script reads them, so no script logic changes.
- The 007 test is a rule ("one below 007's number"), not a pinned number. Existing tests keep their assertions.
- Open questions are `none`. On merge `none` is well formed. Risk high is not understated. Diagram is present. There is no new input structure. Unverified assumptions `none` holds, because the `lock.sh status` and release behavior was read in the code.

## Notes

- Criterion 8's "right after it ends" can only be checked by review reading manage.md, since the repo has no manager-prompt harness. That is consistent with Scope 7.
