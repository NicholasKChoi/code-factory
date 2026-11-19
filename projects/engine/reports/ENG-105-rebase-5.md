# ENG-105 rebase 5

Verdict: rebased and pushed.

| branch | new tip | own commits | PR base | footer |
|---|---|---|---|---|
| eng-105-next-sh-unbulleted-items | 8233a8ade89e949d55bd5b1bb6e0ff61281e71d8 | 3 | main (#154) | n/a, no stack |

- Rebased onto origin/main 1da7761 (replay base cfb8965). Git merged CHANGELOG.md without a conflict; the ENG-105 entry sits alongside main's entries. No other file conflicted.
- Verified: origin/main is an ancestor of HEAD; origin/main..HEAD shows exactly the 3 own commits.
- Pushed with --force-with-lease (18967e5 -> 8233a8a).
- Note: checkout.sh takes the project dir, not the factory dir.
