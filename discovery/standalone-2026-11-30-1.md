# Discovery: standalone, 2026-11-30

Window: 0c5015f..origin/main (f305711), 28 commits. No items.

## Checked
- CI on main: last 30 runs, all success (newest id 46565618820). Nothing failing or flaking.
- Issues: `discovery.sh uncovered` with watermark 264 exited 0 and printed no numbers. Nothing uncovered.
- Dependencies: Dependabot alerts are disabled for the repo (403), so skipped. No outdated check, since the stack is bash and Python with no manifest.
- New debt: no added TODO, FIXME, HACK, or XXX line in non-markdown files in the window.
- Lint drift: `commands.lint` ran clean (bash -n, py_compile, shellcheck -S warning). It ran in the main checkout, which matched origin/main with only untracked files, rather than in a `discovery-lint` scratch checkout.

## Items
none

## Watermarks
alerts=none ci=46565618820 issue=264
