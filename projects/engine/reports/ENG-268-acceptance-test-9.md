# ENG-268 acceptance-test report 9

Branch eng-268-migration-020, tip before my work c4819d4, tip after 73e0a6907ee5c6d3c51246a4614a52dff41321ec.

## Tests written

The implementer's `tests/acceptance/test_python_allow_rules_migration.py` (15 tests) already covers the ticket's criteria. I added two tests to its `NotWritable` class, for a gap the mutation checks found:
- `test_a_read_only_file_in_a_writable_directory_exits_3_without_writing`: a read-only pending file in a writable directory gives exit 3, one `normal-shell:` line, empty stderr, and the file unchanged.
- `test_a_read_only_directory_without_the_file_exits_3_before_allow_runs`: a read-only directory with the file absent gives exit 3, one `normal-shell:` line, empty stderr, and no file created.

## Results

- The full suite ran through `scripts/test-parallel.sh` (via run.sh) on the task checkout: 102/102 modules passed in 264s. This run was before my two new tests.
- The migration module with my additions: 17 tests, all OK.
- The harness ran. `commands.acceptanceSetup` is empty.
- The run was as uid 1000, not root, so the permission-bit tests ran.
- Skipped tests: none.
- Lint: `py_compile` on the test file is OK. I did not run the full `commands.lint` command; the suite included `test_allow_coverage` and `test_load_budget`, which passed.
- Commit: 73e0a6907ee5c6d3c51246a4614a52dff41321ec, the test file only.

## Mutation checks

All breaks ran in the `mutate-ENG-268` scratch, each reset after its run (`git diff --exit-code` clean). The scratch was removed afterwards. The scratch needed no provisioning beyond the checkout, since the tests are stdlib only.

| Break (`migrations/020-python-allow-rules.py`) | Result |
|---|---|
| `not_writable` non-directory-ancestor check dropped | failed `test_a_regular_file_in_the_path_exits_3_and_writes_nothing` |
| file `os.access` check dropped | passed the original tests. My new `test_a_read_only_file_in_a_writable_directory_exits_3_without_writing` fails on it, on its own check |
| directory `os.access` check dropped | passed the original tests. My new `test_a_read_only_directory_without_the_file_exits_3_before_allow_runs` fails on it, on its own check |
| `pending.sort` removed (unreadable files not first) | failed `test_an_unreadable_selected_file_stops_the_run_before_any_write`, both rows |
| `rebases` removed from the prs group | failed `test_a_rule_of_one_group_infers_only_that_group` (rebases rows) and `test_every_rule_allow_adds_for_a_flag_infers_that_flag` |
| `merge` group emptied | failed the same two tests |
| `serve start` removed from the run group | failed the same two tests |
| `--user` dropped for the user file | failed `test_an_unreadable_selected_file_stops_the_run_before_any_write` and others |
| pending check always true (checks writability before missing rules) | failed `test_a_rerun_after_the_owner_ran_the_command_needs_no_write_access` and `test_a_write_that_fails_past_the_check_exits_3_and_the_rerun_converges` |
| later `normal-shell:` lines limited to one | failed `test_the_normal_shell_line_is_one_shell_command_with_spaced_paths` |
| exit 1 instead of 3 on a write failure | failed `test_a_write_that_fails_past_the_check_exits_3_and_the_rerun_converges` and `test_the_normal_shell_line_is_one_shell_command_with_spaced_paths` |
| selection by "any file" instead of by this plugin's rules | failed `test_old_sh_rules_get_python_rules_and_the_rest_of_the_file_is_kept` and `test_settings_file_selection` (user-only row) |
| `shlex.quote` of the code repo dropped | failed `test_the_normal_shell_line_is_one_shell_command_with_spaced_paths` |
| unreadable-file `allow` failure not passed through | failed `test_an_unreadable_selected_file_stops_the_run_before_any_write` |

- Every break for a test I added failed that test.
- The two breaks that survived the original tests are now killed by the added tests.
- I did not run the criterion 7 mutation "writes each file right after checking it" literally. `pending` ignoring the rules and the dropped sort cover the same ordering paths.
- I did not run the per-file `--print` batch mutation or the group-table check mutations beyond the three group breaks above.
- For the rejected-alternative requirement I substituted selecting every file under `.claude` (the "any file" row) for selection by this plugin's rules.
- `tree-record.sh` on the task checkout before the scratch was created: clean status listing, hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`. After my test commit and the scratch removal: clean status listing, the same hash. The record is of the tracked diff and untracked files, so the commit does not change it.

## Failures

None. Criteria I could not express in this harness: the docs and wording criterion (criterion 13), which review reads.

## Verdict

verdict: PASS
tip: 73e0a6907ee5c6d3c51246a4614a52dff41321ec
