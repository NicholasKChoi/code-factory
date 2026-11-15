# ENG-006 acceptance-test 1

Result: PASS. Tip 7282c01 (branch eng-006-rewrite-checkout-statements, base main). No commit made; no test written.

Harness ran: `python3 -m unittest discover -s tests/acceptance` in the task worktree: 234 tests, OK (expected failures=1).

## Tests
- `test_simplify_rebase_up_sequence_keeps_upper_commits` (tests/acceptance/test_checkout.py:895, added by the implementer): PASS in both rows (retask False and True). Pins the criterion: with the old tip from `git merge-base eng-1 eng-2`, `checkout.sh fetch` then `git rebase --onto` leaves `git log eng-1..eng-2` as exactly `upper`, and eng-1 is an ancestor of eng-2. The retask row asserts `checkout.sh task` re-fetched eng-1 into the eng-2 checkout, and that merge-base still equals the fork point.

## Mutation checks (all undone with `git checkout -- scripts/checkout.sh`; `git diff --exit-code` clean)
1. scripts/checkout.sh:514, `cmd_fetch` reads the local ref instead of calling `fetch_branch`: fails at the final ancestor assertion (merge-base != eng-1 tip), retask=False.
2. scripts/checkout.sh:411, `fetch_base` made a no-op: both rows fail, but on `task` setup (`update_ref ... nonexistent object`), so this one is weaker evidence.
3. scripts/checkout.sh:486 and 488, `reconcile_and_fetch` skips `fetch_base`: retask=True row fails on `assertEqual(head(up, refs/heads/eng-1), head(lower))` (test line 909, re-fetch pin); retask=False passes. Confirms the row-2 setup is real.

The test's `rev-parse` clause (the old tip equals the new tip after a re-fetch is what the `assertEqual(old, fork)` guards) was not mutated separately; it is a test-side assertion with no production code to break.

## Criteria
- Simplify rebase-up test criterion: met.
- All other criteria are prompt text, verified by review (not expressible in this harness).
- Failures: none.
