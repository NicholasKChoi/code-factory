# ENG-158 docs report

- Branch: eng-158-guide-gates-tree-record, tip 511c39b4a6afe0b04d32b6aafc5fdfd53a898778
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-158-guide-gates-tree-record

## Docs touched
- docs/guide.md: GATES row of the component table lists `tree-record.sh`.

## Doc claims
- "`tree-record.sh` (implementer and acceptance-test: prints the work tree's uncommitted status and a content hash, taken before and after a mutation check so the two compare)". True per the header of scripts/tree-record.sh (status listing plus final `hash` line, taken before and after a mutation check) and agents/implementer.md:152, agents/acceptance-test.md:97.

## Removed claims
None.

## CONTEXT.md Design docs rows
None.

## Checks
- Lint (`commands.lint`) does not check docs; not run. No codegen. No links added.
- Every script in the row exists under scripts/. Scripts named in the four gate agent files (checkout, code-repo, run, serve, ticket-lint) are all in the row.
- Diff: only docs/guide.md.

## Out-of-scope findings
- agents/review.md does not name tree-record.sh; common.md Tests defines the record, and only implementer and acceptance-test cite it in their reports.
- CHANGELOG.md `## Unreleased` not touched (ticket scoped to one doc); the manager may want an entry.

## Status
needs_review
