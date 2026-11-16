## Summary
The `checks-evidence.sh` acceptance test now pins the script's one-line verdict wording, which callers parse. A qualifying run must print `#<pr>: qualified at <head>` with the exact head SHA as the captured value. A declined run must not match that pattern and must read `not qualified at <head>`. The check is added to the decision table test and to the pending-at-the-bound case.

Non-goals: no change to `checks-evidence.sh`.

## Merge risk
**low** - test-only: a revert fully undoes it, it touches no public surface, and it pins existing behavior.

## Review focus
No hotspots: the change adds test assertions only, and production code is unchanged.

## Reviewer guide
Reviewable change: +0/-0 LoC (excluded: unit tests, +14 in the acceptance test)
- [`tests/acceptance/test_checks_evidence.py`](https://github.com/NicholasKChoi/code-factory/pull/108/files#diff-f9aec50053ae97b984410d720f2f193a1626090a091295e576a2c447550ca9ea) - the new `assert_pin` helper anchors the match at line start, so `not qualified at` cannot satisfy it. Verify that the helper runs on both the qualifying rows and the declining rows.

## Invariants and scope
Invariants touched: none

🤖 Generated with [Claude Code](https://claude.com/claude-code)

<!-- cf-stack -->
### Stack

Merge bottom-up (this PR marked `->`):

- -> #108
