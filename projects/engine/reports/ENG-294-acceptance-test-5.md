# ENG-294 acceptance-test report

## Tests written

The implementer's `test_upgrade_plan.py` and `test_upgrade_plan_model.py` already cover the ticket's criteria, so I wrote only what they leave open. New file `tests/acceptance/test_upgrade_plan_messages.py`:

- `test_a_wrong_argument_count_prints_the_usage_line_and_nothing_on_stdout`: 0, 1, and 3 arguments exit 2 with exactly `usage: upgrade-plan.py <FACTORY_DIR> <PROJECT_DIR>` on stderr and empty stdout.
- `test_a_factory_dir_without_repo_md_carries_the_callees_message`: a missing `REPO.md` exits 2 with `upgrade-plan.py: state-version.py exited <n>: ...no REPO.md in <dir>`. The existing test only asserts that stderr is non-empty.

## Results

- Existing `test_upgrade_plan*.py`: 50 tests, all passed. The harness ran: `run.sh` over `unittest discover -s tests/acceptance`.
- New file: 2 tests, both passed. (My first run failed on a bug in my test, where `plan()` with no arguments falls back to the defaults. I fixed the test to call `run_script` directly.)
- Lint pieces run: `bash -n`, `py_compile`, `test_allow_coverage`, `test_load_budget`, and `migration-check`. All passed. Shellcheck is skipped by the command when not installed, and no `.sh` file changed.
- Commit: 624d2ec4d2d18df3deb99ea14d6093c4d8a43855 (test file only).

## Skipped tests

None.

## Mutation checks

The checks ran in the `mutate-ENG-294` scratch, where I committed my new file. The scratch was removed afterward. I ran no provisioning commands; the repo is stdlib only.

- `scripts/upgrade-plan.py:65`, the argument check (`len(argv) != 3` changed to `< 2`, so one and three arguments are accepted). The usage test failed on `1 != 2` for the 1-argument row and on the message for the 3-argument row.
- `scripts/upgrade-plan.py:68`, the state-version message with `: {versions}` dropped. The REPO.md message test failed on the regex.
- `scripts/upgrade-plan.py:66`, usage text `<FACTORY_DIR>` changed to `<FACTORY>`. The usage test failed on the exact-string assertion in rows 0, 1, and 3.
- The scratch file was reset after each break with `git checkout -- scripts/upgrade-plan.py`, and `git diff --exit-code` was clean.
- Rows and assertions of the pre-existing tests were not changed by me, so they were not re-mutated.
- `tree-record.py` output (status `?? tests/acceptance/test_upgrade_plan_messages.py`, hash `7481a032d01bade47f24e149d01f46221059565e`) was taken before the scratch and again after removing it. The two match.

## Failures

None.

## Criteria not expressible

None.

## Verdict
verdict: PASS
tip: 624d2ec4d2d18df3deb99ea14d6093c4d8a43855
