# ENG-260 acceptance-test report

Report number is 5: `ENG-260-review-4.md` already exists, so the requested `-4` path was not used.

## Tests written

None. The implementer's `test_head_length_matches_what_merge_accepts` in `tests/acceptance/test_checks_evidence.py` already covers every criterion through the real script boundary. A table has rows for 7, 40, 41 and 64 digits. Each row asserts the exit code, whether `pr checks` was called, the pin on qualified rows, and the "no current head" line with no "qualified at" on declined rows. I added nothing, so there is nothing to duplicate.

## Run

Command: `run.sh <task checkout> "python3 -m unittest discover -v -s tests/acceptance -p test_checks_evidence.py"`.
Result: 12 tests, all OK, 0 skipped. The harness ran. The pre-existing tests are untouched.
Lint: `py_compile` of the spec and `bash -n` of the script passed. I did not run the full `commands.lint`.
Commit: none by me. Tip is 82a4b1c24e858ded25050105dd20cf221164cf2e.

## Mutation checks

All checks ran in scratch `mutate-ENG-260` (created with `checkout.sh scratch`). No dependency install was needed because the code is stdlib only. Each break was reset with `git checkout -- <file>` and `git diff --exit-code`. The scratch was then removed.
Every break was made in `scripts/checks-evidence.sh` and run against `test_head_length_matches_what_merge_accepts`.

| Break | Row or assertion that failed it |
|---|---|
| `:47` regex `{7,40}` to `{8,40}` | 7-digit row: `1 != 0` |
| `:47` regex `{7,40}` to `{7,39}` | 40-digit row: `1 != 0` |
| `:47` regex `{7,40}` to `{7,63}` (the 41-digit decline row is what a wrong upper bound breaks) | 41-digit row: `0 != 1`, printed `qualified at` |
| `:47` regex to `^([0-9a-f]{7,40}\|[0-9a-f]{64})$` (accepts only the 64-digit case) | 64-digit row: `0 != 1` |
| `:48` message "no current head" to "bad head" | `assertIn "no current head"` on the 41 and 64 rows |
| `:48` message gains "qualified at" text | `assertNotIn "qualified at"` on the 41 and 64 rows |
| `:48` decline path also calls `gh pr checks` | `"pr checks" in gh_calls` on the 41 and 64 rows (`True != False`) |
| `:49` `exit 1` to `exit 3` | return code on the 41 and 64 rows (`3 != 1`) |
| `:67` pin printed as `${head:0:7}` (truncated head) | `assert_pin` on the 40-digit row (pin mismatch) |

Choice stated in the criteria: the accepted length is 7 to 40, not 7 to 64. The rejected alternative, a 64-digit allowance, was substituted by the `{64}` alternation break. It fails the 64-digit row, which is the base's behavior for that input.
Every row and assertion of the checked unit matched a break that failed it on its own check. No unmatched item remains.
`tree-record.sh` on the task checkout before and after: status listing empty both times, hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times. The two match.

## Failures

None.

## Criteria not expressible

None.

## Verdict
verdict: PASS
tip: 82a4b1c24e858ded25050105dd20cf221164cf2e
