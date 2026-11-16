# ENG-049 acceptance-test 1

Verdict: PASS. Tip aad37f4 (no new commit; no test changes needed). Harness ran.

## Tests (existing in tests/acceptance/test_checks_evidence.py, reviewed against the ticket)
- test_decisions: Scope cases 1-6 as table rows (stale recorded head, logged GREEN at current head, GREEN at other SHA with babysit true/false, GREEN for PR 13/123, SHA prefix/extension, wait qualifies), plus nothing-recorded case. Pass.
- test_7 bound: exit 124 at a 2s bound. Pass.
- test_8: failed or empty `gh pr view` fails closed, only `pr view` called. Pass.
- Usage test: exit 2, no gh call; header lists args and exits. Pass.
- Allow tests: plain allow.sh adds the rule; header names script. Pass.

Full `python3 -m unittest discover -s tests/acceptance`: 279 tests OK. `bash -n` and `shellcheck -S warning scripts/*.sh` clean.

## Mutation checks (all undone; `git diff --exit-code` clean)
- scripts/checks-evidence.sh GREEN gate forced true: "nothing recorded" case failed.
- recorded head used as current head (`head=${recorded:-$head}`): case 1 and empty-head case failed.
- PR number dropped from the GREEN grep: case 5 (PR 13/123) failed.
- babysit-false branch disabled: cases 1, 4, 5 failed.
- SHA boundary removed: case 5 extension failed.
- `timeout "$bound"` removed: test_7 failed.
- `gh pr view` failure ignored: test_8 and many decision cases failed.
- allow.sh rule line removed: test_plain_allow_adds_the_checks_evidence_rule failed.

## Failures
None.

## Not expressible
Manage.md prose criteria (open-PR pass text, intake, sweep, CHANGELOG): prose in a command prompt, no harness; left to review.
