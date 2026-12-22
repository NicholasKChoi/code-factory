# Rebase: eng-307-drive-loop-model onto main (base-behind-conflict)

| branch | new tip | own commits | PR base | footer |
|--------|---------|-------------|---------|--------|
| eng-307-drive-loop-model | aea5310ffb9f8d64ee95cfcd1f7282a5708ba6ef | 9 | main | n/a (no stack) |

Old tip dee30ce1; fork point c4a1099. Pushed with force-with-lease.

Conflict: tests/acceptance/test_drive_loop.py, 2 hunks, in the first commit. The branch moved the claude stub
and discovery_off into drive_loop_stubs.py, while main edited them in place (pass-context.sh to
pass-context.py, next.sh wording). Resolved mechanically: kept the removal in test_drive_loop.py and applied
main's two edits to drive_loop_stubs.py. py_compile passes. No tests were run.

Possible follow-up for CI (not changed): test_drive_loop_model.py still names next.sh at lines 439, 832,
833, 838 and 460, while main's next is next.py.

## Verdict
verdict: DONE
pushed: eng-307-drive-loop-model aea5310ffb9f8d64ee95cfcd1f7282a5708ba6ef
