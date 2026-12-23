# Rebase eng-275-port-ci-wait onto main (base-behind-conflict)

| branch | new tip | own commits | PR base | footer |
|---|---|---|---|---|
| eng-275-port-ci-wait | a0b7c0244047a28995531960c3288fb5a10d30d9 | 9 | main (#380) | skipped (no stack) |

Conflicts, all mechanical:
- scripts/merge.sh: main had replaced it with merge.py; the branch's only change was a comment (ci-wait.sh -> ci-wait.py). Kept the deletion and applied the comment edit to scripts/merge.py.
- tests/acceptance/test_plugin_callers.py: PrintedTest.plugin_with; kept main's version, which already handles both forms.

Not run: tests (CI validates).

## Verdict
verdict: DONE
pushed: eng-275-port-ci-wait a0b7c0244047a28995531960c3288fb5a10d30d9
