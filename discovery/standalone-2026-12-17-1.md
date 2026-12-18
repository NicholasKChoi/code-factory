# Discovery report: standalone, 2026-12-17

Window: 725d9b6..origin/main (10 commits). Items: none.

Checked:
- CI on main: 30 runs listed; every run after watermark 49909068988 succeeded (latest 50015987286 on 1ecc272). Older failures (49712671851, 49711116709, 49618646992) predate the watermark and later runs passed.
- Issues: `discovery.sh uncovered ... 310` printed nothing, so every open issue above 310 is named by a backlog line, ticket, or board item. Highest open issue is 322.
- Dependencies: Dependabot alerts disabled (HTTP 403), skipped. No outdated-check run (no package manifest).
- New debt: no added TODO/FIXME/HACK/XXX lines in the window.
- Lint drift: ran commands.lint pieces in scratch `discovery-lint` at origin/main. Syntax, py_compile, allow-coverage, load-budget, and migration-check all passed. shellcheck output was clean or the tool absent (the chain exited 0). Scratch removed.

Watermarks: alerts=none ci=50015987286 issue=322
