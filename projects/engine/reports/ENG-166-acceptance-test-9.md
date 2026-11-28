# ENG-166 acceptance-test 9

Branch eng-166-rebase-footer-keeps-pr-body, reviewed tip 6f592f2, new tip **ab86c279e7ea99d1da01dd77db6b5389a2ad6bb8**. Verdict: PASS.

## Coverage of the existing spec
The spec files already added in test_pr.py (FooterTest) cover every ticket criterion through the CLI boundary with a fake gh. I did not rewrite them. I added tests only for the surface they left uncovered.

## Tests written (tests/acceptance/test_pr.py, FooterTest)
- test_argument_errors_are_usage_errors_without_gh: table of rows (non-numeric pr, zero pr, empty marker, missing footer argument). Each exits 2, and no gh call is made.
- test_non_ascii_text_above_the_marker_is_kept_byte_for_byte: UTF-8 and CRLF text above the marker reaches the PATCH body unchanged.

## Run results
- test_pr.py: 17 tests OK (harness ran, fake gh on PATH).
- test_allow_coverage.py: 19 tests OK.
- `commands.lint`: exit 0.
- A full `unittest discover` run hit my 500 s tool timeout, so I do not claim a full-suite pass. Only the two files above were run.

## Mutation checks
Run in scratch `mutate-eng-166` (branch plus my test file committed there), with no extra provisioning. The scripts are stdlib only and `acceptanceSetup` and `codegen` are empty. The scratch file was reset after each break (`git checkout -- scripts/pr.sh`, `git diff --exit-code` clean), and the scratch was removed.
- Non-numeric pr row: deleted the footer branch's `pr =~` check (pr.sh footer arg parsing). The 'non-numeric pr' row failed (0 != 2), and so did the `gh_calls() == []` assertion.
- Zero pr row: changed the regex `^[1-9][0-9]*$` to `^[0-9]+$` (the alternative that accepts 0). The 'zero pr' row failed (0 != 2), and `gh_calls() == []` failed.
- Empty marker row: replaced the `[[ -n $marker ]] || usage` check with `true`. The 'empty marker' row failed (0 != 2), and `gh_calls() == []` failed. My first version of this row never failed, because the footer file lacked `<!--  -->` and the grep rejected it anyway. I fixed it by writing a footer file that contains `<!--  -->`.
- Missing-argument row: replaced `(($# == 5)) || usage` with `true`. The row failed (1 != 2).
- `gh_calls() == []` assertion: failed under each of the pr and marker breaks above.
- Non-ASCII test: replaced the binary read in the splice with a text-mode `open(old_path).read().encode()`. The test failed (1 != 0).
- Tree record of the task checkout: before `M tests/acceptance/test_pr.py` with hash c5f3fdea9c353e715e32fd0a73407beabcebdea1, and after I committed, a clean listing with hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f. The two differ only because I edited and then committed my test file there. No production file changed, and the breaks never touched the task checkout.

## Failures
None.

## Not expressible
None.

## Notes
The review's non-blocking note about `self.sent` persisting across table rows in test_splice_cases still holds. I left that spec alone.
