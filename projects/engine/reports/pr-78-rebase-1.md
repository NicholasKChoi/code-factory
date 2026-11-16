# PR 78 rebase 1

| branch | new tip | own commits | PR base | footer |
|---|---|---|---|---|
| eng-032-prune-merged-openprs | f5ab821cb27b57d1761c8a182c5de901359524f3 | 2 | main | unchanged (single-PR stack, already correct) |

Rebased onto origin/main (90c9074) with `git rebase --onto origin/main HEAD~2`. No conflicts arose, so nothing needed resolving in CHANGELOG.md or commands/manage.md; no conflict markers remain. Verified origin/main is an ancestor and `origin/main..HEAD` is exactly the 2 own commits. Force-pushed with lease (a1f905e -> f5ab821).
