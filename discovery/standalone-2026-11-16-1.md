# Discovery: standalone, 2026-11-16

Window: 4e8a59d..origin/main (f774eaf). Watermarks in: alerts=none ci=43815903271 issue=87.

## Checked
- CI on main: 30 runs listed. Every run after the ci watermark (43815903271) is success except the newest (43927585335, f774eaf), still in progress. No failures, no flakes.
- Issues: open issues above 87: only #99. Not in BACKLOG.md, any TASK-GRAPH.md, or QUESTIONS.md.
- Dependabot alerts: 403 (disabled for the repo); skipped. No package manifest, so no outdated check.
- New debt: no TODO/FIXME/HACK/XXX added in the window.
- Lint drift: ran commands.lint on origin/main in scratch checkout discovery-lint (bash -n, py_compile, shellcheck -S warning): exit 0, no warnings. Checkout removed.

## Items

1. Bot: start a drive pass for each project when the service starts (GitHub #99)
   - Pipeline: standalone chore. Priority: standard. Confidence: standard.
   - Evidence: issue #99 gives the proposal and acceptance. bot/run.py `discovery_loop` calls `discovery.sh due` once at startup and starts a loop (`start_drive`) only for due scanners (bot/run.py ~line 129-140); `drive_on_answer(project)` already gates opt-in. Nothing starts a pass at boot, and a pass queued before a restart is lost.
   - Why it matters: waiting work (ready tickets, open PRs, unrouted answers) sits untouched until the next hourly check after every bot restart.
   - Why not high: a judgment remains on whether this is a bug or a small feature, and on a "loop already running" check.

## Watermarks
alerts=none
ci=43927585335
issue=99
