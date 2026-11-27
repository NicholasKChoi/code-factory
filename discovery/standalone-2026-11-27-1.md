# Discovery: standalone, 2026-11-27 (run 1)

Window: base 7bfd7081 (origin/main has no commits since). Watermarks in: alerts=none, ci=45769594773, issue=219.

## Checked
- CI on main: no runs newer than 45769594773 (success). No failures.
- Issues: `discovery.sh uncovered` printed 220 (exit 0). Read it; it is work.
- Dependencies: Dependabot alerts disabled (403), skipped. No outdated check run (no direct manifest of note).
- New debt: no commits since last SHA, so no added TODO/FIXME lines.
- Lint drift: skipped, base unchanged since the last run so nothing could be new.

## Items

1. GitHub issue #220: Scratch files: one subdirectory per agent and ticket, never a relative path
   - Pipeline: standalone chore, Priority medium. Confidence: standard.
   - Evidence: issue body quotes the `references/common.md` Shell commands line ("For scratch files use the scratchpad directory ... or a dir in your checkout") and a game-mvp case where two parallel implementers overwrote each other's scratch script and left stray files in the state dir. Suggested edits: tighten that common.md bullet, and have the `commands/manage.md` state commit list untracked state-root files and log an `issue:` for non-factory ones.
   - Why: parallel agents share the scratchpad and their cwd is the state dir, so unscoped or relative scratch paths collide and pollute state.
   - Judgment remaining: the manage.md part is a prompt change; owner may want it split. Hence standard, not high.

## Watermarks
alerts=none ci=45769594773 issue=220
