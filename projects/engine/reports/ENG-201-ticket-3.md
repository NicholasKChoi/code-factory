# ENG-201 ticket (re-spec 1)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-201-run-pass-lint-graph.md

## Summary

"Pass --graph to the post-ticket and post-rework lint calls in run-pass.py" (Bug, component scripts, ~20 LOC, depends on ENG-194, Risk standard). Re-specced for the two spec-gate-2 gaps:

- Gap 1 (risk handoff vs `--graph` Risk lint error): Scope now states that `on_ticket` checks the report's `risk` against the graph row before the lint; on a mismatch it returns the risk-change handoff and does not run the lint that pass (the next pass's spec check lints the settled ticket). On a match the lint runs and any error, including a file Risk that disagrees with the row, yields the `ticket-lint` error handoff. Criterion 3 (respec 1) names the observable outcome for a ticket with both a risk change and an unrelated lint error (risk-change handoff, no `ticket-lint` error handoff; fails if the lint runs first). New criterion 4 (respec 1) guards that a lint error with matching risk still hands off.
- Gap 2 (which warnings are logged): Scope now says each stdout line containing `: warning: ` on a zero exit is logged through `log`, other stdout lines are not. Criterion 5 (respec 1) asserts the warning's message text appears in the pass log (driver stderr) for each of the two lint calls and the pass continues.

Also: LOC estimate updated to 20; Scope's search line now records that no doc (`run-pass.py` docstring, `commands/manage.md`) states the risk-check/lint order and that `test_risk_drift_hands_off` passes either order (its ticket file Risk matches the row). Searches: `tests/acceptance/test_run_pass.py` has no test pinning the lint-before-risk order; `test_lint_failure_after_rework` is the only fake-lint case.

Diagrams: none (single component, not a core control loop).

Open questions: none. Overlap: none found.

ticket-lint (`--graph --spec`, origin/main) exits 0 with no output.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-201-run-pass-lint-graph.md
risk: standard
questions: 0
