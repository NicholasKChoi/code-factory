# ENG-108 acceptance-test 9

Verdict: PASS. Commit 2bd1ed5 on eng-108-checks-evidence-always-waits (was 4c9ddd0).

Harness ran: `python3 -m unittest discover -s tests/acceptance` at 4c9ddd0: 510 tests OK. After my test, test_checks_evidence: 8 OK.

Spec files the diff edits (test_checks_evidence.py, test_merge.py) cover AC1-AC5, AC7 (no-green usage row) and the bound. AC6 (docs wording) is not testable here (the repo forbids wording tests).

Gap found and filled: test_7 asserted exit 124 and elapsed < 15 s but not that no gh/ci-wait process outlives the call.

Test written: `ChecksEvidenceDecisionTest.test_bound_leaves_no_gh_process_running` (tests/acceptance/test_checks_evidence.py). The hanging `gh pr checks` stub records its pid and sleeps 120 s. After the 2 s bound the script must exit 124 and the pid must be gone. Passes.

Mutation checks (mine only):
- scripts/checks-evidence.sh, the `timeout "$bound" bash ci-wait.sh` line, changed to `timeout --foreground`. The new test failed (orphaned gh held the pipe, so the subprocess timed out at 60 s). Undone with `git checkout`; `git diff --exit-code scripts` clean. Caveat: this failure is a subprocess timeout, not the pid assertion itself.
- With the first version (sleep 30) the same mutation passed, because the orphan expired before the check. I lengthened the sleep to 120 s and kill the pid in cleanup.
- Not separately mutated: the `pidfile exists` assertion and the final pid-gone assertion (the latter is reached only when the call returns).
- I did not re-mutate the existing specs' rows; the implementer's report covers them.

Failures: none. Criteria not expressible: AC6 (doc wording).
