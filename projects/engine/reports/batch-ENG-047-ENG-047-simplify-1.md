# ENG-047 simplify pass 1

Verdict: one trim committed.

- Loaded common.md, REPO.md styleSources (CLAUDE.md, common.md, upgrade.md), LESSONS.md (fail-closed rule for scripts/**).
- Change: `guard_replay` in scripts/checkout.sh repeated the `--is-ancestor` rc handling that the new `is_ancestor` helper does. It now calls `is_ancestor ... || die 4`, dropping the `rc` local and two lines. Behavior is the same: not an ancestor dies 4, other git failure dies 1 (still fails closed).
- Rest of the diff (CHANGELOG, noisy_git test helper, tests) reviewed; nothing to trim. Comments meet the bar.
- Checks: `bash -n` and `shellcheck -S warning` clean. Ran tests/acceptance/test_checkout.py (the only tests covering this script; no browser/e2e): 152 passed.
- Nothing pushed. New tip: see commit on eng-047-checkout-is-ancestor-fail-closed (`git rev-parse HEAD` in the checkout).
