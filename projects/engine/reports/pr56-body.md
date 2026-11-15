## Summary
Breaks one over-100-column line in `commands/init.md` (discovery step) and one in `commands/manage.md` (batch gate, Tech-lead item) in two. Only line breaks move; no wording changes. Non-goals: any other line or behavior.

## Merge risk
**low** - whitespace-only change to two command docs; no public surface or `criticalPaths` symbol, a revert fully undoes it.

## Review focus
No hotspots: line breaks inside prose, no logic or wording change.

## Reviewer guide
Reviewable change: +6/-2 LoC (including the changelog entry)
- [`commands/init.md`](https://github.com/NicholasKChoi/code-factory/pull/56/files#diff-7528de41e7db58db3e60d449ef4ddea402a6de7c8f31facf87e47e46cfba33e3) - splits one long line; verify the sentence reads the same.
- [`commands/manage.md`](https://github.com/NicholasKChoi/code-factory/pull/56/files#diff-4840ad7e18ecc310c0c737fea8fad3df576a8d9cc5c95c460fcd74afc64d3264) - splits one long line; verify the sentence reads the same.

## Invariants and scope
Invariants touched: none. Wording of both commands is unchanged.

<!-- cf-stack -->
### Stack

Merge bottom-up (this PR marked `->`):

- -> #56

🤖 Generated with [Claude Code](https://claude.com/claude-code)
