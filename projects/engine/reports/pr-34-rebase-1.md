# PR #34 rebase 1

Rebased `eng-002-acceptance-cases-lock-graph-discovery` onto main 7505daede108cb383c16e4f31a670583bbe84b32.

| branch | old tip | new tip | own commits | PR base | footer |
|--------|---------|---------|-------------|---------|--------|
| eng-002-acceptance-cases-lock-graph-discovery | e408d1a | 66c79ea6291d5ae0c97c3c55f7aef8222a24ef29 | 3 | main | unchanged (single-branch stack, already correct) |

Own commits: d14b4aa, 53c12f1, 66c79ea. Ancestor check passed; force-pushed with lease.

Conflict: CHANGELOG.md only, in `## Unreleased` on the first commit. Resolved by keeping both: main's entries (drive log, ticket-lint Docs, checkout.sh) first, then this branch's acceptance-cases entry, then the existing harness entry. Nothing else changed. No other file conflicted.

Tests: `python3 -m unittest discover -s tests/acceptance` on the rebased tip: 158 tests, OK (expected failures=1). `bash -n` not run: no scripts changed (only CHANGELOG.md and three test_*.py files).
