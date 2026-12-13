# Discovery report: standalone (2026-12-13, run 2)

Scanner: standalone. Window: ee92991..origin/main (empty; origin/main is still ee92991).

## Checked

- CI on main: the 12 latest runs, all `success`, newest 46821534849 (ee92991). Nothing failing or flaky.
- Issues: `discovery.sh uncovered` with watermark 309 exited 0 and printed no numbers. The highest open issue is 310, and it is already covered by a BACKLOG line, ticket, or board item.
- Dependencies: the Dependabot alerts API returned 403 (alerts disabled), so that check was skipped. No manifest with direct dependencies a major version behind was checked, because the stack has none beyond bot/requirements.txt, and nothing in the window changed it.
- New debt: no commits since the last SHA, so no added TODO/FIXME lines.
- Lint drift: skipped. The base has not moved since the last run, so no new warnings are possible.

## Items

None.

## Watermarks

alerts=none ci=46821534849 issue=310
