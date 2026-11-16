## Summary
A reworked upper task in an open stack never reached its PR when the lower task's PR was open and unchanged. The Batch gate only batched a `tested` task whose dependencies were all in the batch or `integrated`, and an open, unchanged lower PR is neither, so no batch formed and the rework commits stayed local.

The Batch gate now lets an update task (one whose open PR is behind its branch tip) batch on a **base-only** dependency. That dependency's row must be `in_review` or `awaiting_merge` with an open PR, its tip must equal the PR's recorded head (looked up from `gh pr view` when it is not recorded yet), and none of its own dependencies can be in the batch. The base-only branch is not a batch member, so it is never simplified, rebased onto, pushed, re-marked, or PR-edited, and it is left out of the batch name and the risk list. Tech-lead lists it in its scratch checkout and starts the combined diff and the no-commits-ahead check at its tip. It also leaves it out of flags, the all-`low` check, and untested hotspots, and requires it to be an ancestor of the member above it.

Failure behavior: a dependency in any other state (another status, or an open PR whose tip differs from its recorded head) still leaves the task unbatched for the pass.

Non-goals: a new (no-PR) task still waits for its dependency to be `integrated`, and the Graph rule for `spec_ready` to `ready` does not change. This does not handle a base-only branch above a batch member or a dependency whose open PR tip differs from its recorded head. The rebase agent is unchanged.

## Merge risk
**low** - prose-only change to the manager and tech-lead prompts with no config field, CLI argument, state file format, or `criticalPaths` code; a revert fully undoes it.

## Review focus
No hotspots: the change edits only prompt text, which no test can pin. It narrows what tech-lead pushes rather than widening it: a base-only branch is never pushed and its PR is never created or edited.

## Reviewer guide
Reviewable change: +62/-27 LoC (prose in two prompts; CHANGELOG entry included)
- [`commands/manage.md`](https://github.com/NicholasKChoi/code-factory/pull/79/files#diff-4840ad7e18ecc310c0c737fea8fad3df576a8d9cc5c95c460fcd74afc64d3264) - Batch gate step 1 adds the base-only dependency rule and its exclusions. Steps 2 to 4 say how a base-only branch passes through simplify, suite, and tech-lead, and `run` step 5, the Checkouts table's tech-lead row, and Recorded PR head now match. Check that the rule applies only to update tasks, requires the tip to equal the recorded head, and never lets a base-only branch reach a push or headSha record.
- [`agents/tech-lead.md`](https://github.com/NicholasKChoi/code-factory/pull/79/files#diff-f74435267dcf7b4f076f31a19aa7799ca60fc19347618c4ad0f33684e5453ddb) - updates the description, the Load items (`**base** (open PR #<n>, not pushed)` marker, scratch branch list, bottom base for the combined diff), the risk and hotspot scope, and push steps 1 to 4. Check that the stack check requires the base-only tip to be an ancestor of the member above it and that no push or `gh pr create`/PATCH step can target a base-only branch.

## Invariants and scope
Invariants touched: rules agree across agents (the manager and tech-lead now share one definition of an eligible batch and the same base-only marker). No path gains a new push, PR create, un-draft, or merge. The Graph rules, the rebase agent, and the Rebases section are unchanged.

<!-- cf-stack -->
### Stack

Merge bottom-up (this PR marked `->`):

- -> #79

🤖 Generated with [Claude Code](https://claude.com/claude-code)
