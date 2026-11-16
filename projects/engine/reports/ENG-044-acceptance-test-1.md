# ENG-044 acceptance-test 1

Verdict: PASS. Tip 2bc66a0d729e5a82b2c1c484eeae5963fec3a5f8. No commit made (no test files written or changed).

## Tests (written by the implementer, in tests/acceptance/test_checkout.py, class SimplifyRebaseOnCopyOfLowerReworkTest)
- test_identical_copy_is_dropped_by_the_step_two_rebase: AC1 preconditions (cherry `+` list, both syncs `updated`, own-commit lists unchanged, patch-id equal) and AC2 (only `upper` in eng-1..eng-2). PASS.
- test_copy_with_different_context_is_dropped_by_the_step_two_rebase: same, patch-id differs. PASS.
- test_conflicting_copy_fails_the_step_two_rebase_and_abort_restores_the_tip: AC3 (non-zero rebase, HEAD moved before abort, after abort HEAD == pre tip, symbolic-ref refs/heads/eng-2, no rebase-merge dir). PASS.

Harness ran: `python3 -m unittest discover -s tests/acceptance -p test_checkout.py`: 155 tests, OK (68s).

## Mutation checks
- Conflict test: replaced `rebase --abort` with `rebase --quit` (test_checkout.py, step_two); failed at `self.assertEqual(self.head(up), pre)` (HEAD differs). Undone with git checkout; git diff clean.
- Identical/context tests: the behavior under test is git's own drop of already-upstream patches in step 2, with no repo production code behind it. A break of checkout.sh replay (line 425) made setup fail (exit 4 `unknown switch`), a setup error rather than the behavior assertion, so it is not counted as a valid mutation. Undone; diff clean. These two are not mutation-verified on the dropped-copy assertion.

## Failures
None.

## Not expressible in this harness
AC4 and AC5 (manage.md and agents/rebase.md wording) and the CHANGELOG entry are prose; not testable through the harness. Diff shows manage.md step 2 carries the abort, HEAD-check, stop, tasks `tested`, nothing pushed, Needs you wording. scripts/checkout.sh is untouched in the diff.
