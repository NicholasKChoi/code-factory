# ENG-304 acceptance-test

## Tests written

None. The diff already adds `tests/acceptance/test_pull_main.py` and `tests/acceptance/test_pull_main_model.py`, and together they cover every ticket criterion observable through the script boundary. I checked each criterion against them:

- Fast-forward with no merge commit, and untracked files not blocking: `test_fast_forwards_a_clean_checkout_behind_origin`, `test_untracked_files_do_not_block`.
- Every skip reason and each operation marker, with the checkout unchanged: `PullMainSkipTest` rows derived from the model's transitions, plus the model's `test_sh_*` and `test_py_*` cases.
- `current` at the tip and ahead of origin: `test_current_changes_nothing`, `test_ahead_of_origin_is_current_and_changes_nothing`.
- Usage errors (exit 2, message naming `pull-main.py`, no stdout): `test_each_usage_error_exits_2_naming_the_script_with_no_stdout`.
- A guard git failure exits with git's own status and prints no line: `test_a_failing_git_guard_exits_with_gits_status_and_prints_no_line`.
- The path argument may be a task checkout or the state dir: `test_a_checkout_path_resolves_to_the_main_checkout`, `test_the_factory_dir_acts_on_the_code_repo`.
- The `.sh` is gone and the `.py` exists: `test_the_live_sh_is_gone_and_the_py_exists` and `test_the_sh_is_gone_and_the_py_starts_with_the_shebang`.
- The docstring names: `test_the_docstring_names_the_py_and_no_sh_script`.
- The base-rules call line: `test_allow_coverage.py`.

## Run

I ran this in one `run.sh` command in the task checkout, with no `commands.acceptanceSetup` set (the field is empty): `python3 -m unittest -v test_pull_main test_pull_main_model test_allow_coverage test_load_budget`. 96 tests ran and all pass; the harness ran. The tail of the output shows "OK" with no skipped count. The checkout was clean before and after the run. The tip is `2ce4ad22e417e9c12621a3236bc7a53f9ca23e4f`, and I committed nothing.

## Skipped tests

None.

## Mutation checks

I added no tests, rows, claimed cases, or assertions, and I changed none, so there is no checked unit and I ran no break. The implementer's mutation record in `ENG-304-implementer-9.md` covers the existing items, including the two claim rows for the model test that review asked for. I made no scratch checkout and did not edit the task checkout.

## Failures

None.

## Criteria not expressible in this harness

- The 60-second fetch bound, whose kill path a test cannot wait out. The ticket lists it as an unverified assumption.
- The criteria marked review-checked text, meaning no `pull-main.sh` mention in prompt files.

## Verdict
verdict: PASS
tip: 2ce4ad22e417e9c12621a3236bc7a53f9ca23e4f
