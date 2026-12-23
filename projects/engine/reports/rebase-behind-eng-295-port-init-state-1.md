# Rebase (base-behind-conflict): eng-295-port-init-state

| branch | new tip | own commits | PR base | footer |
|---|---|---|---|---|
| eng-295-port-init-state (#385) | 0e46851c | 2 | main | n/a (no stack) |

Replayed onto origin/main (87df98d) from old parent tip 5351180. One conflict (modify/delete on scripts/init-state.sh): main only changed a message string (migrate-state.sh to migrate-state.py). Resolved mechanically by deleting the .sh as the PR does and applying the same string change to scripts/init-state.py. Pushed with force-with-lease.

Follow-up for the owner: tests/acceptance/test_migrate_state.py:264 (came from main) still runs `scripts/init-state.sh`, which this PR deletes. That test will likely fail in CI until it points at init-state.py. I did not edit it (not a conflict).

## Verdict
verdict: DONE
pushed: eng-295-port-init-state 0e46851c
