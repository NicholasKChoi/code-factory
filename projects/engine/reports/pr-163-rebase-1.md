# PR 163 rebase 1

Replayed 2 own commits from 5a7c99b onto origin/main e87d311, no conflicts. Force-pushed with lease.

| branch | new tip | own commits | PR base | footer |
|---|---|---|---|---|
| eng-108-checks-evidence-always-waits | 4d211d28a79e427bf0f424d4edefe96dda179496 | 2 (a07cb77, 4d211d2) | main | already correct (single PR, `- -> #163`); unchanged |

Verified: origin/main is an ancestor of HEAD; `origin/main..HEAD` shows exactly the 2 own commits. GitHub's mergeable field still read CONFLICTING right after the push, which is likely stale and worth rechecking.
