## Summary
The Final summary order in `commands/manage.md` had no step for filing handoff items, so a drive pass with `questionBoard` true could file them at an unspecified point, possibly after the state commit, leaving them uncommitted. The order now has a filing step after the message is built and before the `ended` line and the state commit. The message is amended to name each filed item's `Q<n>`. A filing that fails is logged as an `issue:` line before `ended`, the message gets the Factory issues bullet, and the item stays under Needs you without a `Q<n>`. Items the closing board check routed, or the board already shows open, are skipped. Other modes and `questionBoard` false skip the step. Handoffs now points at that step, except a required upgrade found while loading state, which is filed at once before the pass stops. Non-goals: handoff item content and format, commit rules, scripts.

## Merge risk
**low** - prose-only change to one command file and the changelog; a revert undoes it, no `criticalPaths` symbol, no script, config, or schema touched.

## Review focus
No hotspots: prose-only; no test can read the command text, so the order is checked by reading `commands/manage.md` Final summary against Handoffs and the drive End step.

## Reviewer guide
Reviewable change: +28/-16 LoC (all prose; no generated code, no tests)
- [`commands/manage.md`](https://github.com/NicholasKChoi/code-factory/pull/104/files#diff-4840ad7e18ecc310c0c737fea8fad3df576a8d9cc5c95c460fcd74afc64d3264) - Final summary gains the handoff filing step (renumbering the commit to step 6); Handoffs refers to it; the drive End step lists the filing. Verify no other statement of the order puts filing after the commit.
- [`CHANGELOG.md`](https://github.com/NicholasKChoi/code-factory/pull/104/files#diff-06572a96a58dc510037d5efa622f9bec8519bc1beab13c9f251e97e657a9d4ed) - Unreleased entry.

## Invariants and scope
Invariants touched: rules agree across agents (the mode-end order is restated in Handoffs and the drive End step, both updated). Does not change handoff content, commit rules, or the read-only file system rule.

<!-- cf-stack -->
### Stack

Merge bottom-up (this PR marked `->`):

- -> #104

🤖 Generated with [Claude Code](https://claude.com/claude-code)
