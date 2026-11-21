# Tech-lead: batch ENG-116-ENG-116

## Decision

PASS. No blockers and no untested hotspots. Opened a stacked draft PR.

- https://github.com/NicholasKChoi/code-factory/pull/169 - base `main` - new - head 7c0bb709107a2fa9454479538b9cb9a89ae2e614

### Merge risk
**low** - a revert fully undoes it, it changes no arguments or exit-code meanings of `ticket-lint.py` and no state format, touches no `criticalPaths` file, and lint tests pin each new rule.

### Review focus
No hotspots: the only code is one additive lint rule. Acceptance tests pin each of its branches: missing line, bare `none`, a present path, a missing path with and without `--spec`, and skipped tokens. The rest is prompt and template prose.

## What was reviewed

- Commit range: 9c8c67d (merge-base with origin/main)...7c0bb70, one commit.
- Files: CHANGELOG.md, agents/ticket.md, bot/tests/test_ticket_lint.py, pipelines/debug.md, pipelines/docs.md, pipelines/standalone.md, scripts/ticket-lint.py, templates/ticket.md, tests/acceptance/test_ticket_lint_spec.py.
- LoC: +120/-15 total; +78/-12 reviewable (tests excluded).
- Rebase check: origin/main has moved two commits since the fork (5399bda, 7df5ba3). `git merge-tree` merges it cleanly, with no CHANGELOG conflict.
- Invariants checked:
  - Rules agree across agents holds: the heading `## Proposed docs item` reads the same in the agent and the standalone pipeline, and debug and docs both point at the standalone filing step.
  - State upgrades are never skipped: the template change is additive guidance inside a comment, and no state format changes.
  - Merging stays gated: no new gh calls.
  - Plugin paths stay portable: no absolute paths.
- Open questions: PROJECT.md has none.

## Non-blocking notes

- `pipelines/standalone.md` says its filing step also covers a re-spec. Re-spec launches of the ticket agent are driven from `commands/manage.md`, which does not point at this step. A manager running a Bug re-spec might therefore not file a newly reported `## Proposed docs item`. The impact is low: the ticket's `Docs: none <title>` line still records the missing doc. A one-line pointer in manage.md's re-spec step would fix this.
- `docs_line` returns the first line in Context that starts with `Docs:`, including one inside a copied `### Evidence` subsection. In practice the rule puts the line last, so this is cosmetic.
