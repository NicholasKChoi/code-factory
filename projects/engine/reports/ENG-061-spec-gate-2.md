# ENG-061 spec-gate 2

Verdict: READY

Checked at origin/main (after `git fetch origin`).

- Grounded: `scripts/checks-evidence.sh` prints `#<pr>: qualified at <head> (logged babysit GREEN)` (line 45) and `(checks passed)` (line 58). It prints `not qualified at <head>` at lines 51, 59 (124) and 60 (other ci-wait codes). `ChecksEvidenceDecisionTest.test_decisions` and `test_7_checks_pending_at_the_bound_exit_124_and_leave_no_process` exist. `test_decisions` today asserts only one stdout line containing the head.
- manage.md lines 838 and 1125 read the pin as the SHA after `qualified at`, as the Context says.
- Table coverage matches Scope. Exit 0 rows are case 2 (logged GREEN) and case 6 (ci-wait pass). Non-zero rows are the exit 3 rows and case 3 (ci-wait exit 1, printed as "ci-wait.sh exited 1"). Exit 124 is in test_7.
- The anchored pattern is a stated rule, not a guessed value. The mutations (reword, drop `not `) can fail against the existing code.
- Invariants: "Rules agree across agents" is adjacent (the test pins what manage.md reads). No criterion contradicts it.
- Risk low (test only), On merge `none`, Unverified assumptions `none` (local stubs only), no open questions, no doc changes needed, no overlap with other tickets, and no input validation involved.

Notes (non-blocking):
- Out of scope: test_8 (failed or empty `gh pr view`) also has no output-wording assertion. This is a fail-closed path where the script exits non-zero, so it is fine to leave as is.
- The `<pr>` in the pattern is the literal `12` the table already passes.
