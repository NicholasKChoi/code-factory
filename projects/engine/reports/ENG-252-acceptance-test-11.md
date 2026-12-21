# ENG-252 acceptance-test 11

Tip 7f468ac2f074d34024e93ac099d3001b09f6c2e9. Harness: `tests/acceptance` unittest on `ScratchCase`, run through `run.sh` in the task checkout (`commands.acceptanceSetup` is empty).

## Tests written

None. The diff already adds `tests/acceptance/test_automerge.py` (20 tests). It covers the exit order, every class, each adjacent class pair, the stale-body mapping, stack, pin, checks exits, the repeat rule and detail-head drop, never-ready-or-merge, and `open`. It also covers the usage text. I judged it complete against the ticket's acceptance criteria and wrote no duplicate. No commit made; the branch is unchanged.

## Results

- `test_automerge.py`: 20 run, 20 pass.
- `test_merge.py` (existing `merge.sh` component tests): 33 run, 33 pass.
- Skipped tests: none.

## Mutation checks

Run in the `mutate-ENG-252` scratch, on the existing spec's assertions. No provisioning was needed, since the code is stdlib only. `tree-record.sh` on the task checkout gave the same output before and after: an empty status listing and hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`. Each break was reset and `git diff --exit-code` was clean. The scratch is removed.

| Break (`scripts/automerge.py`) | Test it failed |
|---|---|
| risk compare `>` changed to `>=` (`first_unmet`) | `test_qualifies_printing_only_the_pin_when_the_risk_is_at_or_below_the_maximum` |
| stale-body check run before the gate check | `test_stale_body_check_runs_only_once_risk_and_gate_hold` [gate unmet] |
| `unsaved` mapped to `stale-body` instead of `gate` (`stale_body`) | `test_open_items_map_to_stale_body_or_gate...` (`'stale-body' != 'gate'`) |
| stack counts a dependency with no PR (`blocking_dependency`) | `test_only_an_open_pr_below_blocks` [dependency without a PR] |
| open-pr pin taken from the recorded head instead of `<line>` (`pin_or_no_head`) | `test_pin_source_per_caller_and_the_no_head_cases` |
| repeat rule compares the pin, not the recorded head: a working alternative (`qualify`) | `test_repeat_rule_holds_back_a_logged_line...` [gate for open-pr again, its pin elsewhere] |
| exit 5 read as `checks-pending` (`checks_class`) | `test_a_non_zero_checks_exit_is_never_passing_evidence` |
| `open` lists an `integrated` PR (`open_declines`) | `test_lists_each_open_latest_decline_by_pr_number` |
| `open` keeps the first decline line, not the last | `test_prints_the_later_line_from_needs_you_on` |
| detail ending in a head SHA not dropped (`decline_lines`) | `test_a_detail_ending_in_a_head...` |
| state read before the empty `maxMergeRisk` exit (`settings`) | `test_usage_and_config_and_state_errors_exit_before_any_gh_call` |

My first attempt at the repeat-rule break crashed with a `NameError`. That proved nothing, so I redid it as the working alternative above.

I did not re-mutate every table row of the implementer's tests; the implementer's own record plus the spot checks above stand.

## Criteria not expressible in this harness

The prose criteria (`manage.md` section content and size, citation resolution, the Stale PR body bullet, the guide row) are read by review, not tested.

## Failures

None.

## Verdict
verdict: PASS
tip: 7f468ac2f074d34024e93ac099d3001b09f6c2e9
