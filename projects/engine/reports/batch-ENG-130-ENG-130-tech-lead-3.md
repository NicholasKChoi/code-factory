# Tech-lead gate: batch ENG-130-ENG-130

**Decision**: PASS - draft PR opened. No blockers, no untested hotspots.

## PRs (bottom to top)

- https://github.com/NicholasKChoi/code-factory/pull/192 - base `main` - new - head `fecb52ef115bed8923f3c1b6b27b2060b3c929e0` (branch `eng-130-board-questions-link-code-permalinks`)

### Merge risk
**low** - prose-only prompt change; a revert fully undoes it, and it touches no public surface, schema, script, or `criticalPaths` symbol.

### Review focus
No hotspots: a prose rule in one agent prompt that changes only the link form of drafted board items; no script, state format, or gate decision changes.

## Reviewed

- Range: `b39335838741864378344cbf670d7d52f82f0569...fecb52ef115bed8923f3c1b6b27b2060b3c929e0` (2 commits: b079db7, fecb52e)
- Files: `agents/research.md` (+14), `CHANGELOG.md` (+3). Total +17/-0.
- Invariants checked: Rules agree across agents (fetch form matches agents/ticket.md and agents/spec-gate.md, both `git fetch --no-auto-maintenance origin`); State upgrades never skipped (no template, REPO.md field, or state format change); Merging stays gated (no gh pr calls added); Plugin paths portable (`${CLAUDE_PLUGIN_ROOT}/scripts/code-repo.sh`).
- Stack check: single member on `main`; diff holds only this task.
- Title set by `pr.sh create`; body set by `pr.sh body` (exit 0).

## Non-blocking notes

- The new rule has research run `git fetch` in the code repo's main checkout. ticket and spec-gate already do the same, so this adds no new kind of write, but it does give research a write to the main checkout that it did not have before.
- The new paragraph has one line over the file's usual wrap width (`agents/research.md` line 57). This is cosmetic only.
