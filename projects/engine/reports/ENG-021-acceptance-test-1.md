# ENG-021 acceptance-test 1

Verdict: PASS. Tip ec53492680de18e331fb81a83be421f4295c8709 (task branch eng-021-push-over-https-fallback). No new commit: the implementer's `tests/acceptance/test_push.py` already covers the contract, so I added none.

## Tests (9, all pass; harness ran: `python3 -m unittest discover -s tests/acceptance -p test_push.py`, 6.9 s)
- test_reachable_origin_pushes_once_with_no_retry: criterion 1.
- test_unreachable_ssh_retries_over_https_and_lands: criterion 2 (HTTPS push URL and gh credential helper in logged argv, retry lands, origin URL unchanged).
- test_https_conversion_forms: criterion 3 (scp and ssh://, with and without .git, port dropped).
- test_origin_without_https_form_is_pushed_once: criterion 4 (https://, file://, local path; exit 128, one push).
- test_remote_rejection_exits_1_and_is_never_retried: criterion 5 (non-fast-forward and failed lease; no retry; remote ref unchanged).
- test_bare_lease_push_lands_on_https_retry: criterion 6.
- test_hanging_transport_is_killed_and_retried: criterion 7 (wall clock about 2x timeout, both failures named).
- test_default_timeout_is_30_seconds, test_timeout_variable_overrides_default: criterion 8 (via a `timeout` shim argv log).

## Mutation checks (all on scripts/push.sh, each undone with `git checkout --`; final `git diff --exit-code` clean)
- Delete the credential.helper `-c` line: test_unreachable_ssh_retries... fails on the credential.helper assertion.
- Retry on any non-zero (`rc -ge 1`): both subtests of test_remote_rejection... fail on `retries() == []`.
- Keep the port / mangle host in https_form: test_https_conversion_forms and test_unreachable... fail on the URL assertion.
- Double `.git`: test_https_conversion_forms fails on the URL assertion.
- Retry with `push "$https_url"` instead of `push origin`: test_bare_lease... and test_unreachable... fail (128 != 0).
- Default 30 -> 31: test_default_timeout_is_30_seconds fails on the ` 30 git ` assertion.
- Drop 124/137 from retry trigger: test_hanging_transport... fails (0 != 1 retries).
- Never fall back: test_bare_lease..., test_hanging..., test_https_conversion_forms fail.
- Fixed https URL for every origin: test_https_conversion_forms fails (the no-fallback test's failure was cut off by `head`, so test_origin_without_https_form_is_pushed_once is not confirmed mutation-killed).
- Remove `timeout`: the default, override, and hang tests ERROR (shim log missing), not on a behavior assertion; weak but other mutations cover them.

## Gaps
- Criterion 9 (prompt wording grep) and the unit/lint commands are not expressible in this harness; I ran only `py_compile`, `bash -n`, and `shellcheck -S warning` on the new files, all clean.
- test_origin_without_https_form_is_pushed_once has no confirmed mutation kill, as above.

No failures; no impl-defects or spec-gaps.
