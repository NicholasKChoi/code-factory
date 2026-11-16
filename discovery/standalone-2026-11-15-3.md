# Discovery: standalone, 2026-11-15 (run 3)

Window: after sha 2060a3a (base now 2ac0d1e), marks alerts=none ci=43771202260 issue=50.

## Checked
- CI on main: 2 runs after the ci watermark (43774813077, 43771202260 and earlier all success). No failures, no flakes.
- Issues: open issues above 50: only #64. Issues #39-#50 are at or below the watermark (seen earlier).
- Dependabot alerts: disabled for the repo (403). No outdated-deps check (no package manifest).
- New debt: no TODO/FIXME/HACK/XXX lines added in 2060a3a..origin/main.
- Lint drift: skipped; CI lint is green on the new base head, so nothing new since the last SHA.

## Items

1. init: offer gh PR and merge allow rules, with user-level scope (GitHub #64)
   - Evidence: issue #64 body: `scripts/allow.sh` and `commands/init.md` never offer `gh pr create` / `gh pr merge` rules; `gh pr merge --squash --admin` was denied in a headless drive pass and 9 green PRs waited. Not in BACKLOG.md or any TASK-GRAPH.
   - Pipeline: standalone chore, Priority standard. Confidence: standard (owner-authored full proposal; the pipeline is clear, but the main checkout already has uncommitted edits to `scripts/allow.sh`, `commands/init.md`, `commands/upgrade.md`, `commands/manage.md` and `tests/acceptance/test_checkout.py` that look like this work in progress, so the owner may be doing it by hand).
   - Why: without these rules `autoMerge` and the tech-lead gate stall unattended runs.

## Watermarks
alerts=none ci=43774813077 issue=64
