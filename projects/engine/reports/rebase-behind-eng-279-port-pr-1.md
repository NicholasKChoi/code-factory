| branch | new tip | own commits | PR base | footer |
|---|---|---|---|---|
| eng-279-port-pr | 4d30b4537c409d1f0c971cd2b67cec04754aa537 | 4 | main | n/a (no stack) |

Rebased onto origin/main. Two mechanical conflicts, both resolved by combining main's rename of run.sh to run-command.py with this branch's pr.sh to pr.py rename: commands/manage.md (allow.py flag list) and tests/acceptance/test_allow.py (script tuple). Old tip 6bc38130.

## Verdict
verdict: DONE
pushed: eng-279-port-pr 4d30b4537c409d1f0c971cd2b67cec04754aa537
