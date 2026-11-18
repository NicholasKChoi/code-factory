# Tech-lead: batch ENG-081-ENG-081 (tech-lead-3)

## Decision: PRs opened

No blockers, no untested hotspots.

## PRs (bottom to top)

- https://github.com/NicholasKChoi/code-factory/pull/129 - base `main` - **new** - head `633d561c50908c0487e48609a4471ea2f332de1f` - draft. Body set with `gh api` PATCH (succeeded).

### Merge risk (verbatim)

**low** - prompt and reference text only: a revert fully undoes it, and it touches no public surface (API, schema, CLI, config) and no `criticalPaths` symbol.

### Review focus (verbatim)

No hotspots: prose-only change to agent instructions with no executable code; the three statements of the rule were checked to agree with each other and with review's existing test rule.

Issue line: `Fixes #41`. ENG-081 is the only ticket naming `GitHub issue #41`.

## What was reviewed

- Range: `7f40dca...633d561` (merge-base with origin/main to tip), 2 commits (3b617ff, 633d561).
- Files: `agents/implementer.md`, `agents/acceptance-test.md`, `references/common.md`, `CHANGELOG.md`. +25/-14 total, +21/-14 excluding CHANGELOG.
- Stack check: single member on `main`, and the diff holds only this task's commits.
- Rules agree across agents: grepped `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, and `README.md` for mutation-check statements. `agents/review.md:169-175` (another assertion catching the break does not downgrade a finding) agrees with the new unit. `agents/spec-gate.md:86` and `agents/ticket.md:162-171` cover ticket mutation criteria, not the test-check unit, so they need no change. Nothing still says the unit is a whole test.
- No script, template, or REPO.md change, so no migration is needed and no criticalPaths symbol is touched. No absolute plugin paths.

## Non-blocking notes

None.
