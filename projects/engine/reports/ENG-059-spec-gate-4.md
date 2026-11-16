# ENG-059 spec gate 4

Verdict: READY

Read at origin/main: bot/run.py (start_drive, drive_on_answer, discovery_projects, discovery_loop, on_ready with the `router.syncs` guard), docs/guide.md, commands/manage.md, gate-3 report.

## Checks

- Re-spec 4 changes only Type (Feature back to Chore) and records owner answer Q62 A in Context. Scope, criteria, Invariants, Unverified assumption, Risk (standard), On merge (`none`) and Open questions (`none`) are unchanged from gate 3, which passed. The Q62 answer is no longer listed as open.
- Chore with an owner-visible behavior change: the owner explicitly approved the exception (Context), so this is not a gap. The Chore criterion "pre-existing tests keep their assertions" is consistent with Scope, which edits no existing test.
- Code references still hold at origin/main: the helper sits beside `discovery_loop`; the `on_ready` call site after the guard and before the `discovery_loop` task exists; the doc locations (guide CRON node, discovery sentence, `driveOnAnswer` paragraph, manage.md Fresh-session loop) still exist.
- Criteria stay observable and none pins a count, line number or closed list.

## Notes (non-blocking)

- The Re-spec 3 history entry says Type became Feature, and Re-spec 4 reverses it. Both are accurate history, so nothing needs changing.
