## Summary
Adds a root `.gitattributes` that sets `CHANGELOG.md merge=union`. Branches that each add a bullet under `## Unreleased` now merge and rebase without a text conflict; git keeps the added lines from both sides. Non-goals: other files under union merge, reordering or deduplicating entries, changing the rebase agent.

## Merge risk
**low** - a revert fully undoes it, no public surface or critical path is touched; the only behavior change is how git merges one file.

## Review focus
No hotspots: one attribute line and one changelog bullet; no executable logic.

## Preview checks
- [ ] On two scratch branches off one base that each add a different bullet under `## Unreleased` in `CHANGELOG.md`, rebase one onto the other; it finishes with no conflict and both bullets remain.

## Reviewer guide
Reviewable change: +1/-0 LoC (the changelog bullet excluded)
- [`.gitattributes`](https://github.com/NicholasKChoi/code-factory/pull/57/files#diff-618cd5b83d62060ba3d027e314a21ceaf75d36067ff820db126642944145393e) - new rule `CHANGELOG.md merge=union`; verify only that file is matched.

## Invariants and scope
Invariants touched: none. No script, command, agent, or template is edited.

<!-- cf-stack -->
### Stack

Merge bottom-up (this PR marked `->`):

- -> #57

🤖 Generated with [Claude Code](https://claude.com/claude-code)
