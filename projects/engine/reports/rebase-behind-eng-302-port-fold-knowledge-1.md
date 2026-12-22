# Rebase: eng-302-port-fold-knowledge (base-behind-conflict)

| branch | new tip | own commits | PR base | footer |
|---|---|---|---|---|
| eng-302-port-fold-knowledge | 4b808882 (was c8ff8916) | 4 | main (#362) | skipped (no stack) |

Rebased onto origin/main (742abf6c), old parent tip c4a1099d. Conflicts in the commit "Call fold-knowledge.py and delete fold-knowledge.sh", both mechanical adjacent edits against main's next.sh to next.py change:
- commands/upgrade.md: kept `next.py`, used `fold-knowledge.py`.
- tests/acceptance/test_allow_coverage.py: kept `next.py` lines, `python3 .../fold-knowledge.py`.

Remaining `fold-knowledge.sh` mentions are intentional (model origin and absence assertions). No builds run.

## Verdict
verdict: DONE
pushed: eng-302-port-fold-knowledge 4b808882
