# ENG-190 acceptance-test report 7

Tip: 6a0d6040745db929937c89e29bb6e8c53ebafc5b (no commit made; I wrote no new tests).

## Tests written

None. The ticket's script-observable behavior (criterion 1) is already covered by the implementer's added spec
`tests/acceptance/test_checks_evidence.py::RequiredChecksEvidenceTest.test_logged_green_does_not_qualify_a_skipped_required_check`,
which drives `checks-evidence.sh` through its real boundary for `requiredChecks: [ci]` (exit 1, a `pr checks` call) and `[]` (exit 0, no `pr checks` call). The rest of the ticket (criteria 2-6) is prose in `commands/manage.md`, `commands/init.md`, and `docs/guide.md`. CLAUDE.md bars tests on prose wording, so I could not express them in this harness. Review checks them.

## Run

Harness ran: `python3 -m unittest discover -s tests/acceptance -p test_checks_evidence.py` in the task checkout. 12 tests, all OK. `commands.acceptanceSetup` is empty. `test_ci_wait.py` was not run, because the ticket does not touch `ci-wait.sh`.

## Mutation checks

All run in the `mutate-ENG-190` scratch, created from the task branch with `checkout.sh scratch`. No dependency install or other provisioning was needed, because the harness is stdlib Python. Each break was reset with `git checkout -- scripts/checks-evidence.sh`, then `git diff --exit-code`.

1. `scripts/checks-evidence.sh:52` (the shortcut condition `-z $required && $head == $recorded`): dropped the `-z $required` check, a working implementation of "a logged GREEN shortcuts a non-empty list". Run against the `[ci]` row. It failed on its own return-code assertion: `0 != 1 : #12: qualified at aaaa... (logged babysit GREEN)`. Scratch reset.
2. Same line: replaced the condition with `false`, so the shortcut never applies. Run against the `[]` row. It failed on the `"pr checks" in gh_calls == False` assertion: `True != False : ['pr view', 'pr checks']`. Scratch reset.

The `assert_pin` assertion was not failed by either break alone. It is not an item I added. The implementer added it, and it matches the existing pin assertion style, so I left it as is.

State record: `tree-record.sh` on the task checkout, before and after. The status listing was empty both times, and the hash was 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f both times, so the two match. The scratch was removed with `checkout.sh remove`.

## Failures

None.

## Verdict
verdict: PASS
tip: 6a0d6040745db929937c89e29bb6e8c53ebafc5b
