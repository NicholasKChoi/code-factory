## Summary
CI now runs `python3 -m pip install -r bot/requirements.txt` before the unit tests, so the Discord transport, router, and boot-drive tests run in CI instead of being skipped for lack of `discord.py`. No code or test changes; the existing skip guards are untouched. Non-goal: making a failed install fail the tests (the tests still skip on ImportError).

## Merge risk
**low** - CI workflow step only; a revert fully undoes it, no public surface or critical path touched.

## Review focus
No hotspots: one added CI install step and a changelog line; the PR's own CI log is the check.

## Preview checks
- [ ] Open the PR's CI "Unit tests" log; it reports zero skipped tests (previously 21 skipped) and the install step succeeded on ubuntu-latest.

## Reviewer guide
Reviewable change: +5/-0 LoC (workflow step and changelog)
- [`.github/workflows/ci.yml`](https://github.com/NicholasKChoi/code-factory/pull/112/files#diff-b803fcb7f17ed9235f1e5cb1fcd2f5d3b2838429d4368ae4c57ce4436577f03f) - adds the pip install step before Unit tests; verify it sits before the test step.

## Invariants and scope
Invariants touched: none

🤖 Generated with [Claude Code](https://claude.com/claude-code)

<!-- cf-stack -->
### Stack

Merge bottom-up (this PR marked `->`):

- -> #112
