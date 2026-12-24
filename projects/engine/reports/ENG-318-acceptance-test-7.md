# ENG-318 acceptance-test 7

Branch `eng-318-refresh-milestone-prs-behind-base`, tip `58e578280f4f8e5669c0a11751e6a45b1b1b5e54`.

## Tests written

None. The implementer's `tests/acceptance/test_merge.py` (`test_a_milestone_row_is_refreshed_unless_a_live_row_with_a_pr_depends_on_it`, the changed selection row "row with a live dependent", and the existing awaiting_merge and pre-existing skip tests) already cover every criterion observable through the `merge.py refresh` boundary: the milestone refresh with one PUT and the new head recorded, the live-dependent skip, the retired or pr-less dependents not blocking, and the pre-existing skips and failures. No commit made; tip unchanged. The criterion on the `merge.py` header prose is review-checked and not testable here.

## Run

`python3 -m unittest discover -s tests/acceptance -p test_merge.py` in the task checkout through `run-command.py`: 37 tests, OK, 0 skipped. `commands.acceptanceSetup` is empty. The harness ran.

## Mutation checks

The checks ran in scratch `mutate-ENG-318` (`checkout.py scratch`). I ran no provisioning commands, since the repo has no install step. I reset each break with `git checkout -- scripts/refresh.py` and `git diff --exit-code` before the next. The scratch was removed. `tree-record.py` on the task checkout before and after gave the same output (empty status listing, hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`).

- `scripts/refresh.py` dependent check, `if False and ...` (drop check): failed "dependent with a pr", "dependent among several deps" and the selection row "row with a live dependent" on the PUT-count assertion.
- `scripts/refresh.py:22` `RETIRED = ()` (claim: retired dependents do not block): failed the integrated, superseded and discarded rows.
- `scripts/refresh.py` `other_pr and` dropped (claim: with a pr): failed "dependent with no pr".
- Rejected alternative, `tid in other_deps` (raw substring) instead of `state.deps` (the parsed id): failed "row depending on another id" (ENG-0910).
- Status tuple narrowed to `("in_review",)` (claim: awaiting_merge refreshed): failed "milestone awaiting_merge" and the selection test.
- The earlier breaks for the recorded head (`write_head(..., new)` to `head`) and the milestone skip at the base are in implementer-3 and implementer-5. I did not rerun them.

## Skipped tests

None.

## Criteria not expressible

The `merge.py` header prose criterion (review-checked).

## Verdict

verdict: PASS
tip: 58e578280f4f8e5669c0a11751e6a45b1b1b5e54
