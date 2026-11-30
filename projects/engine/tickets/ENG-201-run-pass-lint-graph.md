# ENG-201: Pass --graph to the post-ticket and post-rework lint calls in run-pass.py

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: low
- **Risk**: standard
- **Invariants**: Merging stays gated; Rules agree across agents; Plugin paths stay portable
- **Unverified assumptions**: none
- **LOC estimate**: 20 (two lint calls in `scripts/run-pass.py` gain `--graph`, a warning log on a clean exit, the risk check moves ahead of the lint in `on_ticket`)
- **Depends on**: ENG-194
- **On merge**: none
- **Source**: follow-up of ENG-194

## Context

The script pass driver runs `ticket-lint.py` after a ticket agent returns and after it appends a Rework section, but without `--graph`, while the manager's matching calls in `commands/manage.md` pass it; the driver therefore skips the graph-aware checks (Risk against the graph row, and ENG-194's `sibling-overlap` warning) that a manager pass applies.

### Cause

`scripts/run-pass.py` (`on_ticket`, and the Rework step that calls `write_ticket` then lints) invokes `ticket-lint.py` with only the ticket path, although `self.graph_path` is set and the spec-check call in the same file already passes `--graph`. No test covers the difference: `tests/acceptance/test_run_pass.py` fakes `ticket-lint.py` and never inspects its arguments. Even with the flag, a clean lint prints warnings on a zero exit that the driver discards, so `sibling-overlap` would never reach anyone.

Docs: `docs/guide.md` LOOP

## Scope

- `scripts/run-pass.py`: the lint call in `on_ticket` and the one after a Rework section is written pass `--graph` with the project's TASK-GRAPH.md, as the spec-check call does and as `commands/manage.md` does for the same two steps (end state after ENG-194).
- Same file: when either lint call exits 0, each stdout line that contains `: warning: ` (the lint's `file:line: warning: rule: message` form) is logged through the driver's `log`, so a `sibling-overlap` warning is visible in the pass log; other stdout lines of a clean exit are not logged, and a warning never blocks.
- `on_ticket`: the check of the report's `risk` key against the graph row runs before the lint. When they differ, the existing risk-change return handoff is returned and the lint is not run for that ticket this pass, so no `ticket-lint` error handoff is written for it; the next pass's spec check lints the ticket after the row is settled. When they match, the lint runs as above and any error yields the `ticket-lint` error handoff (including a ticket file whose Risk disagrees with the row it reported).
- Search covered: `scripts/`, `commands/`, `agents/`, `pipelines/`, `references/`, `docs/`, `README.md` for `ticket-lint.py` calls. The only graph-less calls left are those two in `run-pass.py` (`commands/manage.md` is fixed by ENG-194); `docs/guide.md` LOOP only names the script and stays true. Neither the `run-pass.py` module docstring nor `commands/manage.md` states the order of the risk check and the lint after a ticket agent, so the reorder makes no doc untrue. No existing test pins that order (`test_risk_drift_hands_off` lints a ticket file whose Risk matches the row, so it passes either order; the new risk test needs the file Risk to disagree with the row).
- Tests: in `tests/acceptance/test_run_pass.py` (its `fake_plugin` helper), cases for both lint calls. Every existing test keeps its assertions, including the ticket risk-change test and the lint-failure-after-rework test.

**Out of scope:** the spec-check lint call (already passes `--graph`); changing `ticket-lint.py`; printing warnings in handoffs.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] After a ticket agent returns `WRITTEN`, the driver's lint call passes `--graph` with the project's TASK-GRAPH.md. A test with a fake `ticket-lint.py` that fails unless it receives that argument fails at the base.
- [ ] After a Rework section is appended, the driver's lint call passes `--graph` likewise. A test with the same fake covers it and fails at the base.
- [ ] (respec 1) A ticket agent whose report's `risk` differs from the graph row yields the risk-change return handoff and no `ticket-lint` error handoff, with the real `ticket-lint.py` and a ticket file whose Risk disagrees with the row and that also carries an unrelated lint error. A test covers it and fails if the lint runs first.
- [ ] (respec 1) A ticket agent whose report's `risk` matches the row but whose ticket file fails the lint yields the `ticket-lint` error handoff. A test covers it and fails if a lint error is dropped after the reordering.
- [ ] (respec 1) For each of the two lint calls, a lint that exits 0 and prints a `warning:` line has that warning's message text in the pass log (the driver's stderr stream the existing tests read), and the pass continues as on a clean lint; a test per call fails if the warning is dropped or if it blocks.
- [ ] Pre-existing tests keep their assertions.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-29

- Underspecified: how the risk-change handoff wins over the `--graph` Risk lint error in `on_ticket`, and which lint stdout lines count as warnings to log.
- Changed: the report-vs-row risk check runs before the lint and skips it on a mismatch (criteria 3 and 4); only `: warning: ` stdout lines of a clean exit are logged, asserted in the pass log for both calls (criterion 5).
- No branch work exists yet.

## Rework 1 - 2026-11-29 (review)

Source: reports/ENG-201-review-6.md; passed tips: none; bounced tip: 4057bf95b51e692712fc1e08881aa7fe74e2fac0

### Findings

- tests/acceptance/test_run_pass.py:835,853,874,890: four added tests repeat the same three-line re-spec setup with no helper.

### Required fixes

- [ ] tests/acceptance/test_run_pass.py:835 - Add a `FakePluginCase` helper (e.g. `respec_written(self, risk="standard", **ticket)`: `self.row(status="draft")`, then `self.ticket(**ticket)` when given, then `self.reply("spec-gate", needs_spec("x [mechanical]"))` and `self.reply("ticket", WRITTEN.format(risk=risk))`). Use it in the four tests at 835, 853, 874, and 890 in place of their repeated setup, and keep every assertion. Then re-run `mutation-items.sh` and refresh the Mutation checks rows and `at` hash for the moved items.
