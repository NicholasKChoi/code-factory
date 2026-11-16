# ENG-047 implementer report 1

Status: needs_review
Branch: eng-047-checkout-is-ancestor-fail-closed, tip e26ff985e2de11f1d79d087dd017a68a96485192
Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-047-checkout-is-ancestor-fail-closed

## Files
- scripts/checkout.sh: new `is_ancestor` helper (0 yes, 1 no, other status dies 1 "git merge-base failed in $ck"); both `decide_reconcile` probes use it. `guard_replay` untouched (it needs a die 4 on status 1, so it does not share the helper).
- tests/acceptance/test_checkout.py: replaced `test_failing_merge_base_probe_still_leads_to_the_cherry_check` with `test_failing_ancestor_probe_exits_1_before_any_move`. Probe 1 fails with 128; then probe 2 fails with 128 after probe 1 answers a real exit 1. Asserts exit 1, "git merge-base failed", `checkout.sh:`-prefixed stderr, snapshot and HEAD unchanged.
- CHANGELOG.md: Unreleased bullet.

## Tests
- Acceptance: full suite 267 OK (test_checkout.py 152 OK). Unit (bot/tests): OK, 18 skipped.
- Lint: bash -n and shellcheck -S warning clean on checkout.sh (ran directly). py_compile not run by me separately; tests import the module.
- Build/codegen: not set.
- Pre-existing test edited: `test_failing_merge_base_probe_still_leads_to_the_cherry_check`, replaced as the ticket's Scope directs (premise was the defect). Other tests unchanged; genuine exit-1 paths still pass.

## Mutation check
In `is_ancestor` I changed `rc <= 1` to `rc <= 128` in scripts/checkout.sh. Both subtests failed on `assert_exit(done, 1, "git merge-base failed")` (0 != 1: probe 1 fell through and exited 0 with the stderr "RAWGIT boom"; probe 2 reused the checkout). I undid it with `git checkout`, then reapplied the script edit and re-ran the full suite before committing.

## Doc claims
- scripts/checkout.sh `is_ancestor` comment: "Returns 0 when <a> is an ancestor of <b> and 1 when it is not; any other git status exits 1." Matches the function body.
- CHANGELOG bullet: matches `is_ancestor` and the two call sites in `decide_reconcile`.

## Invariants
The fail-closed lesson for scripts/** is upheld. No other invariants touched. scripts/checkout.sh is a criticalPaths file, but the listed symbols (read_rows, judge_checkout, clear_scratch_path) were not changed.

## Unverified assumptions added
None. The ticket's existing assumption (exit 0/1/other) is stood in for by the wrapper git in the test (exit 128).

## Out-of-scope findings
None.
