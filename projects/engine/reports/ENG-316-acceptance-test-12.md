# ENG-316 acceptance-test 12

Delta run on tip c6db7689 (last pass aa87d745). Only tests/acceptance/test_simplify_proof.py changed: the header test now names the one reworded line when comparing the docstring to the archived header.

## Tests written
None. The changed test, `HeaderTest.test_docstring_is_the_archived_sh_header_with_the_name_changed`, is the implementer's. No criterion changed since the last pass.

## Results
`python3 -m unittest discover -s tests/acceptance -p test_simplify_proof.py -v` through run-command.py: 17 tests, all OK. No commit by me. Tip is c6db768941cec73ee949f9f19b0778273405ee66. The harness ran (no acceptanceSetup configured).

## Skipped tests
None.

## Mutation checks
Run in scratch `mutate-ENG-316` (checkout.py scratch of the branch, no provisioning needed beyond the repo itself).
- scripts/simplify-proof.py:24: restored the old wording "only rebased onto the new tip below it". The header test failed on its own assertEqual (docstring differs from the expected reworded line). Reset with git checkout and git diff --exit-code.
- scripts/simplify-proof.py, first "relaunch" in the docstring changed to "relaunchX" (a different header line, to show the comparison still covers the rest). The header test failed on its own assertEqual. Reset the same way.
- tree-record.py of the task checkout before and after: status listing empty both times, hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f both times, so they match. Scratch removed.

## Lint
`py_compile` on the changed test file passed. The full `commands.lint` was not run, because I changed no file.

## Criteria not expressible
None.

## Verdict
verdict: PASS
tip: c6db768941cec73ee949f9f19b0778273405ee66
