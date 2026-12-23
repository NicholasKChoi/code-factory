# ENG-276 acceptance-test report 13

Tip: 8c1098d3791e3218182396842371e59089b45090 (no commit by me).

## Tests written
None. The spec files the diff adds or edits already cover every criterion through the real boundary (the script run as a subprocess against fake gh and fake callees):
- `tests/acceptance/test_checks_evidence.py` covers usage, exit 5 with no gh call, `no current head`, logged GREEN and stale or hex-followed heads, the ci-wait outcomes (0, 124 with both prefixes, other codes, signal death), and the stderr/stdout split.
- `tests/acceptance/test_checks_evidence_model.py` with `models/checks-evidence.json` covers the model, the `sh` and `py` runs, and the deleted `.sh`.
- `tests/acceptance/test_plugin_callers.py`, `test_babysit.py`, `test_gate.py` and `test_open_pr.py` cover the printed-command shape. The allow test is in `test_checks_evidence.py`.

Writing more would duplicate them.

## Run
Harness ran: `commands.acceptance` has no `acceptanceSetup`. I ran it through `run.sh` with `CI=true`.
- `python3 -m unittest discover -s tests/acceptance -p 'test_checks_evidence*.py'`: 100 tests, OK, 0 skipped. With `CI=true` the model's `sh` cases ran (no `require_history` failure).
- `test_plugin_callers.py`: 3 tests, OK.
- Full suite via `scripts/test-parallel.py` (`CI=true`): 128 of 129 modules passed. The one failure is `test_next_property`, which needs the `hypothesis` package. That package is absent from the sandbox, and the module is unrelated to this ticket. Under `CI=true` a missing package fails the test instead of skipping it. It does not touch checks-evidence.
- `test_allow_coverage` and `test_load_budget` passed inside the full run.

## Skipped tests
None in the checks-evidence modules.

## Mutation checks
No tests, rows or assertions were added by me, so no breaks were needed. The implementer's report 11 holds the mutation record for the existing specs. I made no changes to the checkout, and no scratch was created.

## Failures
None attributable to this ticket.

## Criteria not expressible
None.

## Verdict
verdict: PASS
tip: 8c1098d3791e3218182396842371e59089b45090
