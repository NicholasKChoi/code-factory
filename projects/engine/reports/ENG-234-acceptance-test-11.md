# ENG-234 acceptance-test report

Tip tested: cd96fba44606fa0e2944340d6214654203639359 (task checkout, no commit made by me).

## Tests written

None. The implementer's specs (diff-added or edited) already cover every ticket criterion observable through the boundary, so I added no duplicate:
- `tests/acceptance/test_next.py` `MergePickTest`: unconsidered milestone row fires only with maxMergeRisk set; firing and non-firing decline tables run for milestone `none` and `M1`; lean `then:`; `dependsOn` hold-back, integrated parent, and unknown id; `candidates` output, row order, empty output, exit 1 on a bad graph row; extra-argument exit 2 row; merge rule and `candidates` select the same rows.
- `tests/acceptance/test_next_property.py` `NextModelExampleTest`: model agrees for a milestone row (runs without hypothesis).
- `tests/acceptance/test_merge.py` `MergeRunTest`: base mismatch, base read failure, missing, empty, or indented `baseBranch`, and missing REPO.md all exit 3 with a `declined #12 merge-failed:` line, no ready or merge call, and no body file; a quoted `baseBranch` merges with the base read before `gh pr ready`.
- `tests/acceptance/test_load_budget.py`: `MANAGE_LIMIT` 175132.

## Run (harness ran, via run.sh)

- `test_next*.py`: 69 tests, OK, 2 skipped.
- `test_merge*.py`: 42 tests, OK.
- `test_load_budget.py`: 4 tests, OK.
- `test_drive_loop.py`: 62 tests, OK.
- `test_run_pass.py`: 112 tests, OK.

## Skipped tests

`test_next_property.NextPropertyTest.test_forced_pick_runs_unless_an_earlier_rule_fires` and `test_wait_exactly_when_blocked_and_nothing_moves`: hypothesis is not installed. REPO.md `## Tooling gaps` names it as unavailable in the factory environment, and CI installs it. This is a permitted condition and does not block.

## Mutation checks

I added no tests, so nothing I added needs a break. I broke the code under the implementer's tests as a judgment check. Every break ran in the `mutate-ENG-234` scratch, in one `run.sh` call with no setup (`acceptanceSetup` is empty), and no provisioning was needed (stdlib only). Each file was reset with `git checkout --` and `git diff --exit-code`.
- `scripts/next.py` `merge_candidates` (the `dependsOn` clause), changed to `True or ...` (the check is dropped). `test_depends_on_holds_a_child_back_until_its_parent_row_is_integrated` and `test_candidates_prints_open_prs_of_every_milestone_in_row_order` failed, on the child being named while its parent is open.
- `scripts/merge.sh` base equality check, changed to `[[ -n $base ]]`. The "based on its parent's branch" row of `test_a_pr_not_based_on_base_branch_is_declined_before_ready` failed.
- `scripts/next.py` `merge_candidates`, rejected alternative (the base's `milestone == "none"` restriction): 26 failures, among them the milestone rows of the firing and `then:` tables, `test_unconsidered_milestone_row_fires_only_with_max_merge_risk_set`, and the `candidates` and agreement tests.

`tree-record.sh` on the task checkout before and after: status listing empty both times, hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times. They match. The scratch was removed.

## Failures

None.

## Criteria not expressible in this harness

The `manage.md`, `docs/guide.md`, and `pipelines/retro.md` prose criteria cannot be tested, because CLAUDE.md forbids asserting prompt wording. They are left to review. The `test_load_budget.py` check covers the size cap.

## Verdict
verdict: PASS
tip: cd96fba44606fa0e2944340d6214654203639359
