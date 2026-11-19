# PR 163 rebase 2

Replayed 2 own commits onto origin/main (clean, no conflicts) and force-pushed with lease.

| Branch | New tip | Own commits | PR base | Footer updated |
|---|---|---|---|---|
| eng-108-checks-evidence-always-waits | e2df6805b2791151dad5ecdf1eb40605fd099e08 | 2 (77dbcde fix, e2df680 test) | main | no change needed (single-PR stack, already correct) |

Old tip 4d211d28. Verified origin/main is an ancestor of HEAD and `origin/main..HEAD` lists exactly the two own commits. GitHub still showed mergeable=CONFLICTING right after the push; likely stale and not re-checked.
