# ENG-201 acceptance-test report 9

Branch `eng-201-run-pass-lint-graph`, tip `9c16c546fde7cc3d3d86fde7fbdf47dd3108c65a`. No commit made: the diff already adds acceptance specs in `tests/acceptance/test_run_pass.py` that cover every criterion, so I added none.

## Tests written
None. The six implementer-added cases in `FakePluginCase` already pin every criterion through the driver boundary (run as a subprocess against fake and real `ticket-lint.py`):
- `test_lint_after_ticket_gets_graph`: ticket lint receives `--graph` with the project's TASK-GRAPH.md (criterion 1).
- `test_lint_after_rework_gets_graph`: the post-Rework lint receives it (criterion 2).
- `test_ticket_risk_change_wins_over_lint_error`: real lint, mismatched Risk plus an unrelated error; one risk-change handoff, no `ticket-lint` handoff (criterion 3).
- `test_ticket_lint_error_with_matching_risk_hands_off`: `ticket-lint` error handoff (criterion 4).
- `test_warning_after_ticket_is_logged` and `test_warning_after_rework_is_logged`: only the `: warning: ` lines reach the pass log, and the pass continues (criterion 5).

## Run
Harness ran: `python3 -m unittest test_run_pass` from `tests/acceptance`: 111 tests, OK. `acceptanceSetup` is empty. `commands.lint` exits 0 with no output.

## Mutation checks
They ran in the `mutate-ENG-201` scratch (a clean committed tree, so there was no copy-in and no provisioning), with the six tests run against each break. Each break was reset with `git checkout --`, and `git diff --exit-code` passed.

`tree-record.sh` of the task checkout before and after: empty status listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times. They match. The scratch was removed.

All breaks are in `scripts/run-pass.py`:

| Break | Test and assertion that failed |
|---|---|
| `lint_ticket`: drop `--graph` | `test_lint_after_ticket_gets_graph` line 846 (returncode 10 != 0). `test_lint_after_rework_gets_graph` line 855 (error handoff present). Both warning tests failed too, since the fake lint rejects a missing `--graph`. |
| `lint_ticket`: `self.log(line)` replaced by `pass` | `test_warning_after_ticket_is_logged` line 864, `test_warning_after_rework_is_logged` line 873 (warning absent from the log) |
| `lint_ticket`: log every stdout line (rejected alternative to logging only `: warning: ` lines) | `test_warning_after_ticket_is_logged` line 865 (marker-less line found) |
| `lint_ticket`: a warning makes the return code 1 (the warning-blocks alternative) | `test_warning_after_ticket_is_logged` line 863, `test_warning_after_rework_is_logged` line 874 (error handoff) |
| `on_ticket`: risk check disabled, so the lint runs first (the base order) | `test_ticket_risk_change_wins_over_lint_error` line 888 (got a `ticket-lint` error handoff instead of the risk-change one) |
| `on_ticket`: lint error branch disabled (`if False:`) | `test_ticket_lint_error_with_matching_risk_hands_off` line 893 (0 != 10) |
| `on_ticket`: risk-change branch no longer returns | `test_ticket_risk_change_wins_over_lint_error` line 887 (two handoffs, 2 != 1) |

Every added test matches a break that failed it on its own check.

## Failures
None.

## Criteria not expressible
None. "Pre-existing tests keep their assertions" is covered by the full `test_run_pass` run passing.

## Verdict
verdict: PASS
tip: 9c16c546fde7cc3d3d86fde7fbdf47dd3108c65a
