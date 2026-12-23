# Rebase report: eng-286-port-locate (base-behind-conflict)

| branch | new tip | own commits | PR base | footer updated |
|--------|---------|-------------|---------|----------------|
| eng-286-port-locate | 57bbad74 | 2 | main | n/a (no stack) |

Old tip bb87e866. Conflict in tests/acceptance/test_allow_coverage.py (adjacent edits to the same assertion block): main ported question-bot to .py only, the PR ported locate to .py only. Resolved mechanically by keeping both new assertions (question-bot.py and locate.py) after the loop and dropping the stale per-extension lines. The allow_coverage test file passes (20 tests).

## Verdict
verdict: DONE
pushed: eng-286-port-locate 57bbad74
