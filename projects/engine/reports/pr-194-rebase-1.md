# PR 194 rebase 1

Rebased eng-131-pass-context-check onto origin/main (2e56153), replaying 4 own commits from fork point b393358.

| branch | new tip | own commits | PR base | footer |
|---|---|---|---|---|
| eng-131-pass-context-check | 543da91 | 4 | main | unchanged (single-PR stack) |

Conflicts (first commit only): commands/init.md, commands/upgrade.md, scripts/allow.sh. Resolved by keeping both sides: batch-risk.sh (from main) plus pass-context.sh and drive-cost.py (branch) in each list. CHANGELOG.md and manage.md merged cleanly.

Checks: lint clean, unit OK (114 tests, 37 skipped, no discord.py), test_pass_context 16 OK, allow tests 15 OK. Pushed with force-with-lease via push.sh (64cd9ef -> 543da91). PR is MERGEABLE.
