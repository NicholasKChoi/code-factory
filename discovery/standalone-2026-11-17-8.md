# Discovery: standalone, 2026-11-17 (run 8)

Window: after sha 1d2460b (origin/main has no commits past it). Watermarks in: alerts=none ci=44238846382 issue=132.

## Checked

- CI on main: one run after the watermark (44239219245, CI, 1d2460b), success. No items.
- Issues: `discovery.sh uncovered` printed 133 only. Read it; one item below.
- Dependencies: Dependabot alerts are disabled (403); skipped. No outdated check run (no package manifest relevant to the stack beyond bot/requirements.txt; nothing new).
- New debt: no commits past the last SHA, so no added TODO/FIXME lines.
- Lint drift: skipped; no commits since the last SHA, so nothing can be new.

## Items

1. GitHub issue #133: interactive sessions cannot file backlog work or start a drive; `/bug`, `/chore`, `/docs` exist only in Discord (`bot/slash.py` -> `bot/intake.py` `add()`, `start_drive`).
   - Pipeline: milestone. Priority: medium. Confidence: standard.
   - Evidence: the issue body (the plugin commands `init`, `manage`, `managers`, `new-project`, `upgrade` have no equivalent; a 2026-11-17 session hand-wrote four BACKLOG.md bullets and no drive started; `systemctl --user` is blocked in the sandbox).
   - Why milestone: it adds a plugin command plus a sandbox-safe drive-request channel (request file or queue with the `--from-answer` debounce), which needs a design; related to #29, #39 (already in BACKLOG as milestones), so design with them.
   - Why it matters: terminal sessions are the main entry point, and filed work currently sits unstarted until the owner restarts the bot.

## Watermarks

alerts=none ci=44239219245 issue=133
