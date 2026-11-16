# ENG-059 spec gate 2

Verdict: NEEDS_SPEC (one gap, not owner-only)

Read at origin/main: bot/run.py, bot/tests/test_discord.py, scripts/drive-loop.sh, docs/guide.md, commands/manage.md, README.md.

## Gaps

1. Docs / Invariants - Scope misses a doc the change makes untrue. `commands/manage.md` "Fresh-session loop" (line ~872) says "With `driveOnAnswer: true` too, the question bot starts the loop when the owner answers. It waits a minute so answers sent together share a pass." After this ticket the bot also starts it at boot. An implementer following Scope fixes only `docs/guide.md` and the `bot/run.py` docstring and leaves manage.md stale. This is also the "Rules agree across agents" invariant (Paths: commands/**), which the ticket's `Invariants` field does not list. Fix: add the manage.md sentence to Scope's docs list (state that the bot also starts a pass for each opted-in project at boot), add a matching acceptance criterion, and add "Rules agree across agents" to `Invariants`. Update LOC and the doc criterion to include it. (`README.md` line 75 and `pipelines/discovery.md` line 15 stay true; no change needed.)

## Checked and fine

- Grounded scope: `discovery_loop`, `discovery_projects`, `drive_on_answer`, `start_drive`, `on_ready`, the `if router.syncs: return` guard and `DriveHookTest` all exist as described. The guide has the discovery sentence (line 210), the `driveOnAnswer` paragraph (line 330) and the `CRON` node (line 81).
- Unverified assumption matches drive-loop.sh: flock failure with `--from-answer` touches `.rerun` and exits 0; a held manager lock exits 0; the debounce sleep is `CODE_FACTORY_DRIVE_DEBOUNCE` (default 60).
- Per-project (not per-state-dir) de-dup is right: `discovery_projects` keeps one project per state dir, so the ticket correctly says not to reuse it.
- No existing test touches `on_ready`; the existing `DriveHookTest` assertions are unaffected.
- Risk standard is fine: no criticalPaths symbol touched (bot/sync.py is not changed). The ordering concern is bounded, since the helper cannot raise.
- Open questions none; Depends on none; On merge `none` is well formed.

## Notes (non-blocking)

- The `DriveHookTest` stub does `echo "$@" > called`, which overwrites, so a multi-project test needs an appending stub (for example `>>`). Starts are detached, so the test must wait until the expected number of lines appears before asserting, as `answer()` does for one.
- At boot, if a discovery scanner is due, `discovery_loop` also calls `start_drive` without `--from-answer`. The boot loop already holds the lock, so that call exits 1 ("loop already running"), which is harmless because the pass's `next` runs the scanners. Worth one line in the accepted-cost paragraph.
