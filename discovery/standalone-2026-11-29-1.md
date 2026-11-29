# Discovery: standalone, 2026-11-29

Window: 0793c9f..origin/main (6 commits). Watermarks in: alerts none, ci 46188134550, issue 237.

## Checked
- CI on main: all 30 recent runs succeeded. No item. ci watermark = 46223038873.
- Issues: `discovery.sh uncovered` exit 0, printed 240 and 241. Both reported below. issue watermark = 241 (none cut).
- Dependencies: Dependabot alerts disabled (HTTP 403), skipped. No outdated-check run (no package manifest stack).
- New debt: no TODO/FIXME/HACK/XXX added in the window.
- Lint drift: skipped (not run; cheap check left out this pass).

## Items
1. GitHub issue #240: drive pass launches agents in the background, `claude -p` lingers ~10 min and delays the queued pass. Pipeline: standalone bug, Priority medium, confidence standard (the fix has three options: enforce in run-pass.py/hook, kill on result event, or log an issue; owner may want a choice). Evidence: issue body, session 68c69962, `subagent_stats` background 4 / unset 2; contradicts manage.md Files drive-pass rule.
2. GitHub issue #241: drive pass overshoots context cap (166397 vs 120000) across two batch gates without a cap stop. Pipeline: debug, Priority medium, confidence standard (cause unknown: skipped check or mismeasurement in pass-context.sh; first ask is reading session 0da8c53c).

## Watermarks
alerts=none ci=46223038873 issue=241
