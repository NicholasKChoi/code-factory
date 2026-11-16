# PR 79 rebase 1

| branch | new tip | own commits | PR base | footer |
|--------|---------|-------------|---------|--------|
| eng-031-stacked-rework-batching | 8c77451 (was af3ca8a) | 2 | main | not touched (single-PR stack) |

Conflict: commands/manage.md, "Recorded PR head" paragraph in the first commit. Resolved by keeping
both sides: the PR's "also for a dependency's PR whose task is not itself a batch candidate" and
main's "Never fill it for a merged PR". CHANGELOG.md applied cleanly. Verified main is an ancestor,
`origin/main..HEAD` is exactly the 2 own commits, no conflict markers. Force-pushed with lease.
