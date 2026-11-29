# ENG-201 spec gate

ticket-lint (--graph, --spec) exits 0 with no errors or warnings. Dependency ENG-194 tip already passes `--graph` in the `commands/manage.md` ticket and rework lint calls, so Scope's claim holds. `scripts/run-pass.py` lines 912 and 1139 are the two graph-less calls; the line 857 spec-check call already passes `--graph`. No other docs go stale (`docs/guide.md` LOOP only names the script). Risk standard is right: `run-pass.py` is not in criticalPaths.

## Notes

- Criterion 3's existing counterpart `test_risk_drift_hands_off` (tests/acceptance/test_run_pass.py:518) writes a ticket file whose Risk matches the row and only the report says `high`. The new test needs the file Risk to disagree with the row, as the criterion says.
- With `--graph`, the Milestone check (ticket-lint.py ~359) and the other graph rows can add errors for the test fixtures built by `ticket_text`. The implementer should run the existing suite after the change. The criterion that existing assertions stay is the guard.

## Spec gaps

- Scope / criterion 3 - the ticket says the Risk-disagreement lint error "must not replace" the risk-change handoff but not how. `on_ticket` lints first and returns the `ticket-lint:` error handoff on any non-zero exit. With `--graph`, any risk change by the ticket agent makes that lint fail, so the check order or an error filter has to change. An implementer must guess between running the report-vs-row Risk check before the lint, and filtering the `risk` rule out of lint output. The two differ when the ticket has both a risk change and another lint error. - state the rule: when the report's `risk` differs from the row, the risk-change handoff is returned and lint errors are not reported for that ticket this pass (or, if the other lint errors must still win, say so and name how the risk error is told apart). The criterion also names the observable outcome for a ticket with both a risk change and an unrelated lint error.
- Acceptance criterion 4 / Scope bullet 2 - "prints a warning" does not say where warnings are read from or what is logged. The lint prints `file:line: warning: rule: message` to stdout, and a clean exit can carry other output. An implementer must guess whether to log every stdout line or only the `warning:` lines. - state that each stdout line containing `: warning: ` on a zero exit is logged through `log`, and that the test asserts the warning message text appears in the pass log (the stderr stream the existing tests read) for both lint calls.

## Verdict
verdict: NEEDS_SPEC
gaps: 2 owner=0 mechanical=0
