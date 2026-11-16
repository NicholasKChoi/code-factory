# ENG-047 acceptance-test 1

Verdict: PASS. Branch eng-047-checkout-is-ancestor-fail-closed, tip 95002f56f6d02192ea74e7e949f9bad90c6dc40b. No new tests written and no commit made. The implementer's acceptance tests already pin every criterion through the real `checkout.sh task` subprocess boundary.

## Harness run
`python3 -m unittest discover -s tests/acceptance -p test_checkout.py` ran 152 tests, all OK (64s). The checkout was clean afterwards.

## Criteria coverage (existing tests)
- Criteria 1 and 2 (either ancestor check failing with a status other than 0 or 1): `GitStderrTest.test_failing_ancestor_probe_exits_1_before_any_move`. Subtest 1 has the first probe exit 128. Subtest 2 has the first probe answer a real 1 and the second exit 128. Both assert exit 1, the "git merge-base failed" message, `checkout.sh:` stderr prefix, an unchanged snapshot, and an unchanged HEAD.
- Criterion 3 (a genuine exit 1 still reaches cherry, replay and reset): the pre-existing replay and reset tests are unchanged and pass.
- Criterion 4 (no test fakes a failure with exit 1): the new test uses code=128, and the guard row uses code=128.
- Criterion 5 (stderr prefix): `assert_raw_prefixed` in the new test.
- `RepeatTest.test_failing_guard_reads_exit_1_leaving_the_branch` now fails only the third `--is-ancestor` call, so it reaches `guard_replay`.

## Mutation checks (all undone; `git diff --exit-code` clean, `git status` empty)
- scripts/checkout.sh:388, the first `is_ancestor` call replaced by a plain `git_p merge-base --is-ancestor`. `test_failing_ancestor_probe_exits_1_before_any_move` failed on `assert_exit`: `0 != 1`, in both subtests.
- scripts/checkout.sh:391, the same replacement on the second call. The test failed on `assert_exit` for failing_probe=2: `0 != 1`, stderr `checkout.sh: RAWGIT boom`.
- scripts/checkout.sh:416, the `(( rc == 0 )) || die 1 ...` line in `guard_replay` deleted. `test_failing_guard_reads_exit_1_leaving_the_branch` failed on the exit assertion, `0 != 1`, in both rows (the merge-base row and the rev-list row).

## Failures
None.

## Criteria not expressible
None. The INVARIANTS criterion is not a test target.
