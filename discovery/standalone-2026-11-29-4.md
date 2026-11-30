# Discovery: standalone, 2026-11-29 (run 4)

Window: 0c5015fcf720e87c9ec12ba25d3100a6a13fc5b5..origin/main. origin/main is still 0c5015f, so the window is empty.

Checked:
- CI: the 4 base-branch runs after watermark 46327247482 all succeeded (newest 46339445303). Nothing failing.
- Issues: `discovery.sh uncovered ... 263` exited 0 and printed no numbers. Nothing uncovered.
- Dependencies: the Dependabot alerts API returned 403 (alerts disabled), so skipped. No outdated-check run: no new alerts and no direct dependency flagged.
- New debt: no TODO/FIXME/HACK/XXX lines added in the window.
- Lint drift: skipped, since the base has not moved since the last run.

Items: none.

Watermarks: alerts=none ci=46339445303 issue=263
