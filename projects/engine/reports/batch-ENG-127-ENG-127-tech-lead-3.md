# Tech-lead: batch ENG-127-ENG-127

## Decision

PASS. Stacked draft opened. No blockers and no untested hotspots.

## PRs (bottom to top)

- https://github.com/NicholasKChoi/code-factory/pull/187: base `main`, **new**, head f4d83629c3870224d34f13957ae2d18d7a050889 (branch eng-127-rule-exceptions-designed-out-or-scripted). Body set; `pr.sh body` printed `body #187 rewritten`.

### Merge risk
**low** - prose-only prompt change: a revert fully undoes it, and it touches no public surface (API, schema, CLI, config) and no `criticalPaths` file

### Review focus
No hotspots: prompt wording only, with no executable logic. By repo rule, no test asserts prompt wording, and no script or state format changes.

## Reviewed

- Range: 1e658cd07cfa699526bbb98d0036f5c40c9ef1d3...f4d8362 (one commit).
- Files: CHANGELOG.md, agents/spec-gate.md, agents/ticket.md, commands/manage.md. +20/-3 LoC.
- Invariants: "Rules agree across agents" holds. I grepped agents/, commands/, pipelines/, references/, docs/ and templates/ for other lists of spec-gate items or of simplify limits. The only one is ticket.md Lint, and it was updated to "1 to 15 and 17". The other invariants do not apply: there is no template, migration, bot or script change, no PR gating path, and no plugin path.
- Open questions: none in PROJECT.md, and none answered.
- Stack: a single member on main. Dependency ENG-126 is integrated (PR 185).
- Issue line: `Fixes #173`. Only ENG-127 names GitHub issue #173.

## Non-blocking notes

- None.
