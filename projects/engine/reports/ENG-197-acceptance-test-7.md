# ENG-197 acceptance-test 7

Branch eng-197-migration-number-check, base main. Tip before my work efac280; after, 9115f80356dff3c2bf73029762062fc6adebc9b9.

## Tests

The existing tests/acceptance/test_migration_check.py already covers every criterion observable through the script boundary: duplicate numbers (same and different extensions), gap, missing 001, stateVersion above and below, consistent mixed tree, missing template or stateVersion, and the repo's own tree. I did not duplicate them.

Added one test (committed 9115f80):
- test_numbers_with_leading_zeros_08_and_09_are_read_as_base_10: a tree 001..010 with stateVersion 10 exits 0 with no output. This pins the "leading three digits, base 10" rule that existing tests (which stop at 004) leave uncovered.

## Run

Harness ran: `python3 -m unittest discover -s tests/acceptance -p test_migration_check.py` gave 8 tests, OK. test_state_version.py: 2 tests, OK. `commands.lint` parts (bash -n, py_compile) passed; shellcheck is not installed locally and was not run.

## Mutation checks

Run in scratch `mutate-ENG-197`. Provisioning: no dependency install needed (no codegen or acceptanceSetup set); I copied the new test file in and committed it in the scratch.

- scripts/migration-check.sh:16, `n=$((10#${name:0:3}))` changed to `n=$((${name:0:3}))` (the rejected alternative: octal-by-default arithmetic). Run against test_numbers_with_leading_zeros_08_and_09_are_read_as_base_10. It failed at the exit-code and output assertion: `(1, 'stateVersion 10 ...') != (0, '')`. test_the_repos_own_tree_passes also failed there, from the same break. File reset with `git checkout --`, `git diff --exit-code` clean.

The checked unit is only the one test I added; it has one assertion. Pre-existing tests, rows and assertions were left untouched.

tree-record.sh on the task checkout before the scratch (status ` M tests/acceptance/test_migration_check.py`, hash d8337341fc8bbd0bca8d9d0c17df6fea0451319d) and after removing the scratch (same status, same hash) match. The scratch was removed.

## Failures

None.

## Criteria not expressed in this harness

- ci.yml runs the script as its own step of `check`, and the upgrade.md wording: these are file or prompt content, not script behavior, so no test asserts them. The CI step is a workflow file the harness cannot run.
- shellcheck: not installed here; CI runs it.

## Verdict
verdict: PASS
tip: 9115f80356dff3c2bf73029762062fc6adebc9b9
