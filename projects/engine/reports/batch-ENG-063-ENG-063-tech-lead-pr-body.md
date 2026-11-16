## Summary
When the manager's Batch gate simplifies a stack, simplify no longer trims a batch member that has an update task (a task whose PR is already open) above it, directly or through other members. Trimming such a branch forced a rebase of the update task above it, which rewrote commits its open PR already holds: the gate's re-check then stopped the batch on the replay guard (exit 4), and tech-lead's no-force push could not have pushed the rewritten branch anyway. The manager now names those members in simplify's brief, simplify leaves their tips untouched, and its report lists each as a skipped trim. Every other member is simplified as before, including an update task with nothing or only new tasks above it, whose trim is a commit on its own tip and pushes as a fast-forward.

Non-goals: no force push is added anywhere, the rebase agent is unchanged, the re-check logic is unchanged (it still stops on exit 4 for a branch rewritten locally while its origin head stayed put), and a skipped trim is not retried in a later pass.

## Merge risk
**low** - prompt prose only: a revert fully undoes it, it touches no public surface (API, schema, CLI arguments, config, state format) and no `criticalPaths` file.

## Review focus
No hotspots: the change is prose in one manager prompt, which no test can pin. It removes work rather than adding it (simplify skips some branches), adds no push, PR, or merge step, and a manager that misses a member still falls back to the existing exit 4 human-stop before anything is pushed.

## Reviewer guide
Reviewable change: +18/-6 LoC (nothing excluded)
- [`commands/manage.md`](https://github.com/NicholasKChoi/code-factory/pull/111/files#diff-4840ad7e18ecc310c0c737fea8fad3df576a8d9cc5c95c460fcd74afc64d3264) - Batch gate step 2: the brief names members with an update task above them, simplify skips `/simplify` there and reports the skip; the sentence saying the rebase rewrites an update task's branch is replaced. Step 4: the exit 4 stop stays documented, now attributed to a local rewrite in general rather than simplify. Verify a stack with only new tasks, or an update task on top, is still simplified and rebased as before.
- [`CHANGELOG.md`](https://github.com/NicholasKChoi/code-factory/pull/111/files#diff-06572a96a58dc510037d5efa622f9bec8519bc1beab13c9f251e97e657a9d4ed) - Unreleased entry.

## Invariants and scope
Tech-lead's no-force push and its non-fast-forward human-stop are unchanged, and no step opens, un-drafts, or merges a PR. `scripts/checkout.sh`, `scripts/push.sh`, and the rebase agent are untouched.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

<!-- cf-stack -->
### Stack

Merge bottom-up (this PR marked `->`):

- -> #111
