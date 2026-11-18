# ENG-085 acceptance-test 9

Verdict: PASS. Tip 5c0431c3a62b51635a67fd101be115d5056b51ed. No new tests were written, so nothing was committed. FetchBoundTest already covers every criterion.

Harness ran: `python3 -m unittest discover -s tests/acceptance -p test_checkout.py` gave 168 tests, OK (85s). That includes all 9 FetchBoundTest tests and the existing stale-warning tests. Lint (bash -n, py_compile) passes. shellcheck was not run.

## Coverage of FetchBoundTest
- Hang test: SSH and HTTPS retry both hang, for task, scratch and fetch. Pins 2x limit <= elapsed < 2x(limit+5)+5, two fetch calls, one retry, and the stale warning.
- Retry success: timeout and exit-255 rows. Pins fresh refs, no warning, the insteadOf and credential helper arguments, and origin URL unchanged.
- No HTTPS form: https URL, file:// and a local path are fetched once, with no retry, plus fallback.
- Non-retry statuses 1 and 2: one fetch, no retry, stale warning.
- GIT_TERMINAL_PROMPT=0 is set by the script on both attempts.
- A user's GIT_SSH_COMMAND reaches the fetch.
- Default 30 and the env override, with `--kill-after=5`.
- Bad value (abc, 0, -1) for task, scratch and fetch: exit 2, prefix, variable name, quoted value, no fetch, no dirs.
- `remove` ignores a bad value.

## Mutation checks
Each break was made in `scripts/checkout.sh`, FetchBoundTest rerun, then reverted. `git diff --exit-code scripts` is clean.
- No retry: retry-success rows [timeout] and [exit 255], the hang test, and the prompts test failed.
- Drop 124 from the retry condition: retry-success [timeout] and the hang test failed.
- Drop 128 from the retry condition: retry-success [exit 255] and the prompts test failed.
- Retry on any nonzero status: status=1 and status=2 rows failed.
- Remove `GIT_TERMINAL_PROMPT=0`: the prompts test failed.
- Add `GIT_SSH_COMMAND=ssh`: `test_users_ssh_command_reaches_the_fetch` and the hang test failed.
- Default 30 changed to 31: the env={} row failed.
- `--kill-after=5` changed to 6: both rows failed.
- Remove `timeout`: hang and retry tests errored.
- Validator changed to accept 0: the 0 and -1 rows failed.
- Validator changed to accept negatives: the -1 row failed.
- Validator changed to accept anything: the abc, 0 and -1 rows failed.
- Message loses the variable name: the bad-value rows failed.
- Message loses the quoted value: the bad-value rows failed.
- Remove the credential helper: both retry-success rows failed.
- Remove the insteadOf argument: retry-success rows and the hang test failed.
- `https_form` accepts any URL: all three no-HTTPS-form origin rows failed.
- Add `check_fetch_limit` to `cmd_remove` (line 690): `test_remove_ignores_a_bad_timeout` failed.

## Surviving breaks
- **Dropping 137 from the retry condition** survives. No test drives the hard-kill path (an ssh that ignores SIGTERM). The assertions for the other statuses were killed, so only that case is unpinned. It is not a named row or claim, so no test was deleted. I judged it low risk and did not add a test.
- **Removing the "retrying over HTTPS" warn line** survives. No criterion requires that line.

## Failures
None.

## Criteria not expressed
None, except for the 137 path above.
