# ENG-059 spec gate 3

Verdict: READY

Read at origin/main: bot/run.py, bot/tests/test_discord.py, scripts/drive-loop.sh, docs/guide.md, commands/manage.md.

## Checks

- Grounded: `start_drive`, `drive_on_answer`, `discovery_projects`, `discovery_loop`, `on_ready` and its `if router.syncs: return` guard, and `DriveHookTest` exist as described. The guide's CRON node (line 81), discovery sentence (210) and `driveOnAnswer` paragraph (330) exist. The manage.md Fresh-session loop sentence exists (872).
- `discovery_projects` keeps one project per state dir, so the ticket is right not to reuse it. Dedup by `os.path.dirname(board)` is correct.
- Criteria are observable (stub args, drive-loop.log reason, patched `start_drive`). The `on_ready` criterion is review-by-reading, and the ticket says why. No count, line number or closed list is pinned.
- Unverified assumption matches drive-loop.sh: `--from-answer` with a running loop touches `.rerun` and exits 0, and the debounce sleep is `CODE_FACTORY_DRIVE_DEBOUNCE` (default 60).
- Invariants now include "Rules agree across agents". Open questions none. On merge `none` is well formed. Risk standard is fine: no criticalPaths symbol or Sync change. Size is about 30 LOC. No overlap with other tickets found.
- Re-spec 2 gap (manage.md) is closed in Scope, the docs criterion and Invariants.

## Notes (non-blocking)

- The existing `DriveHookTest.answer()` helper waits only for the `called` file to exist, so the multi-project test needs its own wait-for-N-lines loop, as the ticket says.
- The "differs from the other reasons" criterion can be checked by asserting the reason contains `boot` and does not start with `answer`, `/`, or `discovery`.
