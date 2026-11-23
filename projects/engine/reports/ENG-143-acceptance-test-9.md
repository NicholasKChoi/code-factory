# ENG-143 acceptance-test report 9

Verdict: PASS. Branch eng-143-rebase-open-pr-onto-base, input tip 95031ff, new commit 6628955 (tests only).

The implementer's specs already cover the ticket's test criteria: regression, qualification table, --expect, lease, already-on-base, usage table, conflict, scratch removal, and the two checkout cases. I did not duplicate them. The prose criteria (manage.md and docs wording) are not testable by rule, so no test was written for them.

## Tests written
test_rebase.py, ForkTest:
- test_two_graph_rows_for_the_branch_are_a_mismatch: "exactly one graph row" is enforced; exit 4, origin unchanged.
- test_a_pr_stacked_above_the_child_is_a_mismatch: the fork form refuses a child with a PR above it; exit 4, origin unchanged.
- test_expected_tip_may_be_an_abbreviated_commit_name: a 10-hex `--expect` resolves to the commit and the push succeeds.
- test_expected_tip_that_names_no_commit_pushes_nothing: a valid-hex `--expect` naming no commit exits 4, origin unchanged.

test_checkout.py, RepeatTest:
- test_origin_rewritten_with_a_dirty_tree_exits_4_touching_nothing: the new reset case still honors the dirty-tree refusal.
- test_origin_rewritten_twice_resets_to_the_latest_tip: after a reset, the pre-fetch tip is recorded again, so a second rewrite also resets.

## Run
- `python3 -m unittest test_rebase` from tests/acceptance: 24 tests, OK.
- `python3 -m unittest test_checkout`: 170 tests, OK. This includes the implementer's specs and every pre-existing case.
- No setup command (acceptanceSetup is empty). `py_compile` of both files is clean. shellcheck was not run: no script changed.

## Mutation checks
All ran in the `mutate-ENG-143` scratch, which was provisioned with no commands (stdlib only). I committed my two test files into it; they were the only paths in the task checkout's status listing. Each break was reset with `git checkout --` and `git diff --exit-code` was clean after each.
- rebase.sh, row-count check changed to accept many rows. Against the two-graph-rows test: `0 != 4 : pushed B ...`.
- rebase.sh, stacked-PR mismatch condition replaced by `if False`. Against the stacked-PR test: `0 != 4 : pushed B ...`.
- rebase.sh, `want=$(rev "$expect")` replaced by a literal string compare (`want=$expect`). This is the rejected alternative to resolving the commit name. Against the abbreviated-tip test: `4 != 0 : ... not the expected tip 8f159a92c1`.
- rebase.sh, the `[[ $tip == "$want" ]]` check replaced by `[[ -n $tip ]]`. Against the no-commit-tip test: `0 != 4 : pushed B ...`.
- checkout.sh, reset case disabled (`if false`). Against the twice-rewritten test: `4 != 0` from the replay guard.
- checkout.sh, reset condition changed to `[[ -n $prev ]]`, ignoring the local tip. This is the ticket's named wrong implementation. It was run against the implementer's local-commit guard case: `0 != 4 : updated ...`. My own tests also pass when only the reset is disabled, so the guard case is the matching check.
- checkout.sh, dirty check changed to skip the reset action. Against the dirty-tree test: `0 != 4 : updated ...`.

An earlier run of two of my mutations was mis-written: it matched the wrong condition or the wrong test, and showed passes. I rewrote both correctly and they failed as above.

Task checkout record taken before and after the scratch: status ` M tests/acceptance/test_checkout.py` and ` M tests/acceptance/test_rebase.py`; tracked-diff hash b16ee7eaf5ad1e9decacdbfe1729d17ebfdee563 both times. They match. The scratch was removed.

## Failures
None.

## Criteria not expressed in this harness
The manage.md, README, and docs prose criteria. They are wording, so no test per project rule.
