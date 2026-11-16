## Summary
When tech-lead's push of a batch is rejected as non-fast-forward, the update PRs it already pushed lower in the stack kept their old body, including the old merge risk. Auto-merge could then merge reworked code using a risk rating written for the previous version.

Now, on that stop, tech-lead rewrites the whole body of each update PR it already pushed from the current diff (Merge risk, Review focus, stack footer) before it reports. If a rewrite fails, tech-lead saves the body to `reports/pr-<n>-stale-body-<k>.md` in the project state. While that file exists and the PR is open, the manager retries the PATCH in three places: when tech-lead returns, each time it enters the Batch gate, and whenever Auto-merge considers the PR (babysit GREEN included). Auto-merge does not qualify the PR until the file is gone. The file is deleted when a retry succeeds, when a later tech-lead run rewrites the body, or when the manager finds the PR merged or closed.

Non-goals: the stop still pushes nothing further, opens no PR, and never force-pushes. The normal-path body rewrite, the blockers-before-push path, `scripts/push.sh`, and the other Auto-merge conditions are unchanged.

## Merge risk
**low** - prompt text only. A revert fully undoes it, and it touches no API, schema, CLI, config, or `criticalPaths` file. The new Auto-merge condition can only stop merges, never allow more.

## Review focus
No hotspots: the change is prose in two prompts that no test can pin. If the manager overlooks the stale-body file, behavior is the same as on the base branch: the PR keeps its old body. The only new action is a body PATCH, and no added step opens, readies, or merges a PR.

## Reviewer guide
Reviewable change: +35/-6 LoC (excluded: CHANGELOG.md)
- [`commands/manage.md`](https://github.com/NicholasKChoi/code-factory/pull/81/files#diff-4840ad7e18ecc310c0c737fea8fad3df576a8d9cc5c95c460fcd74afc64d3264) - new **Stale PR body** paragraph in Batch gate, plus a new Auto-merge condition and a non-fast-forward clause in step 4. Check that a stale-body file survives across run logs, that the manager reads the PR state before each PATCH, and that the file is closed (deleted) when a later tech-lead report says the body was rewritten. Without that, an older body could be applied over a newer one.
- [`agents/tech-lead.md`](https://github.com/NicholasKChoi/code-factory/pull/81/files#diff-f74435267dcf7b4f076f31a19aa7799ca60fc19347618c4ad0f33684e5453ddb) - step 3's non-fast-forward stop now rewrites the bodies of update PRs it already pushed, saves any body it fails to apply, and reports per update whether the rewrite succeeded or failed. Check that "no PRs opened" still means no PR was created, and that the file name matches manage.md.

## Invariants and scope
Merging stays gated: nothing added calls `gh pr create`, `ready`, or `merge`. tech-lead.md and manage.md use the same stale-body file name and the same retry and close rules. No checkpoint or graph field and no state migration is added: a missing file means no open item, so existing state dirs need no change.

<!-- cf-stack -->
### Stack

Merge bottom-up (this PR marked `->`):

- -> #81

🤖 Generated with [Claude Code](https://claude.com/claude-code)
