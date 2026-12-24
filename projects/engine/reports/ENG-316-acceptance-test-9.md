# ENG-316 acceptance-test 9

Harness ran: `python3 -m unittest discover -s tests/acceptance -p test_gate.py` in the task checkout, 27 tests, all pass, 0 skipped.

## Tests written
- `tests/acceptance/test_gate.py` `SimplifyTest.test_relaunch_of_both_members_keeps_the_upper_members_base`: a relaunch whose range holds both members keeps `base=eng-1` on the upper line (a dependency inside the brief is named on relaunch too).

Already covered by the implementer's tests, not duplicated: upper depends on lower (`test_high_batch_launches_simplify_with_the_members_bottom_up`), three members with the base the dependency and not the member below (`test_base_is_the_member_depended_on_not_the_one_below`), independent members with three fields (`test_independent_members_carry_no_base`), last dependency bottom-up, and the relaunch whose lowest member depends outside the range (`test_missing_proof_relaunches_once_then_stops`). The prose criterion is not expressible in the harness (agent prose; a wording test is banned).

Commit: aa87d745c05c5766efd06c99c48127f29de0153a (tip).

## Skipped tests
None.

## Mutation checks
Ran in scratch `mutate-ENG-316`, provisioned with no install (stdlib only) and my test file committed there.
- `scripts/gate.py:339` `base = [...]` replaced by `base = []` (never name a base): the new test failed on the brief line (`trim` observed, `trim base=eng-1` expected). Reset with `git checkout -- scripts/gate.py`, `git diff --exit-code` clean.
- `scripts/gate.py:339` replaced by a filter that is always false: same test failed with the same assertion. Reset likewise. (A second form of the first break; no rejected-alternative choice is claimed by the test's name.)
- `tree-record.py` before and after (status ` M tests/acceptance/test_gate.py`, hash f00462a6938c4caac1d70fcf77e4ce14cbefe0da) match. Scratch removed.

## Failures
None.

## Verdict
verdict: PASS
tip: aa87d745c05c5766efd06c99c48127f29de0153a
