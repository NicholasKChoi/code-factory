# Discovery: standalone, 2026-11-25

Window: 169e3fd..origin/main (last run base SHA to now). Items: none.

Checked:
- CI: last 30 base-branch runs, all success, including runs after watermark ci=45345324398 (45739679052, 45746689579). No failures, no flakes.
- Issues: `discovery.sh uncovered ... 209` exited 0 and printed no numbers; nothing uncovered.
- Dependencies: Dependabot alerts disabled (HTTP 403), skipped. Outdated check skipped, no direct dependency manifest.
- New debt: no added TODO/FIXME/HACK/XXX lines in the window.
- Lint drift: skipped (CI runs bash -n and shellcheck; not run locally as cheap check).

Watermarks: alerts=none ci=45746689579 issue=209
