# ENG-047 implementer 2 (rework)

Branch eng-047-checkout-is-ancestor-fail-closed, tip 95002f56f6d02192ea74e7e949f9bad90c6dc40b
Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-047-checkout-is-ancestor-fail-closed

## Files touched
- tests/acceptance/test_checkout.py: `noisy_git(pattern, nth=None, code=1, earlier=None)` extended (exit code, and matches before nth exit `earlier` when set, else reach real git); `test_failing_ancestor_probe_exits_1_before_any_move` uses it (the near-copy is deleted); the `--is-ancestor` row of `test_failing_guard_reads_exit_1_leaving_the_branch` now fails only the 3rd call with 128 (first two hit real git, answering 1 on the diverged branch).

No production change.

## Tests
- Full test_checkout.py: 152 tests, OK.
- py_compile OK; shellcheck present, script unchanged.

## Mutation checks
- scripts/checkout.sh:416 (`(( rc == 0 )) || die 1 "git merge-base failed in $ck"` in guard_replay; ticket said 417, which is the rev-list line) replaced by `true`: guard test fails on the exit assertion (`0 != 1 : reused ...`). Undone.
- scripts/checkout.sh:374 (`is_ancestor` status check) replaced by `true`: probe test fails (2 subtests). Undone.
- First attempt at line 417 broke the script with an unbound variable (a setup error, not counted); undone.

## Doc claims
Docstring of noisy_git: "Matching git calls (all, or only the nth match) print RAW_GIT to stderr and exit `code`. With `nth`, matches before it exit `earlier` when set, else reach real git." True per the wrapper in noisy_git.

## Notes
Ticket's line 417 reference is off by one (rc check is line 416).

Status: needs_review
