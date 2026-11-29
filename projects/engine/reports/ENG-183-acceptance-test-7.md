# ENG-183 acceptance-test

Tip d3296c27a8814ce5f51ebaacf15796142add25e1 (no commit of mine; no new tests needed).

## Tests written

None. The diff already adds `AllowPrintTest` in `tests/acceptance/test_allow.py`, and it covers every criterion observable through the allow.sh boundary:

- `test_print_lists_exactly_the_rules_a_normal_run_adds`: print equals a normal run on an empty settings file, for 5 flag sets.
- `test_print_writes_no_settings_file_or_directory`: no settings file, no directory, no `added` line. Rows: no flag, `--user`, `--user --with-network`.
- `test_print_leaves_an_existing_file_untouched_and_still_prints_present_rules`: byte-identical files with every rule already present, for both the repo file and the user file.
- `test_print_does_not_change_unknown_flag_handling`: an unknown flag exits 2 with the existing message.

The criteria about the prose in `commands/upgrade.md`, `commands/init.md`, and the allow.sh header are review-read criteria. Repo rules forbid tests on prompt wording, so I did not express them in this harness.

## Run

Harness ran (`commands.acceptanceSetup` is empty).

- `test_allow*.py`: 28 tests OK.
- `test_checkout.py`: 169 tests OK.
- `test_[cmu][hep]*.py`, which includes `test_checks_evidence`, `test_merge_message`, and `test_upgrade_plan`: 222 tests OK.
- Lint (`bash -n` over the scripts, `py_compile` over the acceptance tests): exit 0.

## Mutation checks

All ran in the `mutate-eng-183` scratch (`checkout.sh scratch`). The scratch needed no provisioning because the suite is stdlib Python only. `tree-record.sh` on the task checkout gave `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` with an empty status listing before the checks and the same after. Each break was reset with `git checkout -- scripts/allow.sh` followed by `git diff --exit-code` (clean), and the scratch was removed.

Breaks in `scripts/allow.sh` and the check each one failed:

- Disable the print branch (`if $print`, line 93). `test_print_lists_exactly...` failed, and so did the "still prints present rules" test (`1 not greater than 30`).
- Drop `exit 0` from the print branch. `test_print_lists_exactly...` failed on every row.
- Drop the merge rule from print only (line 92). Failed on the `--with-merge` row and the combo row.
- Drop the run rules from print only (line 86). Failed on the `--with-run` row and the combo row.
- Drop the prs rules from print only (line 89). Failed on the `--with-prs` row and the combo row.
- `mkdir -p "$HOME/.claude"` before the print branch. `test_print_writes_no_settings_file_or_directory` failed on all 3 rows (`True is not false`, the directory-absent assertion).
- Print an extra `x: added 0 rule(s)` line. `test_print_writes_no_settings_file_or_directory` failed on all 3 rows (`'added' unexpectedly found`).
- Append a newline to the existing settings file inside the print branch, for both the repo file and the user file. The byte-identical assertions in `test_print_leaves_an_existing_file_untouched...` failed (`...}\n\n != ...}\n`).
- Unknown flag exits 1 instead of 2. `test_print_does_not_change_unknown_flag_handling` failed (`1 != 2`).

The choice that print equals a normal run's added list was checked against the alternative of print that omits a group's rules. That break is the drop-merge, drop-run, and drop-prs entries above.

Two further breaks (`--print` implying `--with-network`, and an unchanged `with_run` or `with_prs` break applied to both the print path and the normal run) passed. The first is behaviorally equivalent, since the print branch runs before network handling. The second is a change to the shared rule list, which the print-vs-normal-run comparison is not meant to pin, because other tests pin the group contents. Neither is a test I added, and no item is left unmatched.

## Failures

None.

## Verdict
verdict: PASS
tip: d3296c27a8814ce5f51ebaacf15796142add25e1
