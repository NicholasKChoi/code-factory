# ENG-201: Pass --graph to the post-ticket and post-rework lint calls in run-pass.py

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: low
- **Risk**: standard
- **Invariants**: Merging stays gated; Rules agree across agents; Plugin paths stay portable
- **Unverified assumptions**: none
- **LOC estimate**: 15 (two lint calls in `scripts/run-pass.py` gain `--graph`, a warning log on a clean exit)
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
- Same file: when either lint call exits 0 and prints warnings, log them with the driver's `log` so a `sibling-overlap` warning is visible in the pass log; a warning never blocks.
- `on_ticket` keeps reporting a Risk change by the ticket agent as the existing risk-change return handoff. With `--graph`, the lint reports a Risk that disagrees with the graph row as an error; that error must not replace the risk-change handoff.
- Search covered: `scripts/`, `commands/`, `agents/`, `pipelines/`, `references/`, `docs/`, `README.md` for `ticket-lint.py` calls. The only graph-less calls left are those two in `run-pass.py` (`commands/manage.md` is fixed by ENG-194); `docs/guide.md` LOOP only names the script and stays true.
- Tests: in `tests/acceptance/test_run_pass.py` (its `fake_plugin` helper), cases for both lint calls. Every existing test keeps its assertions, including the ticket risk-change test and the lint-failure-after-rework test.

**Out of scope:** the spec-check lint call (already passes `--graph`); changing `ticket-lint.py`; printing warnings in handoffs.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] After a ticket agent returns `WRITTEN`, the driver's lint call passes `--graph` with the project's TASK-GRAPH.md. A test with a fake `ticket-lint.py` that fails unless it receives that argument fails at the base.
- [ ] After a Rework section is appended, the driver's lint call passes `--graph` likewise. A test with the same fake covers it and fails at the base.
- [ ] A ticket agent that returns a Risk different from the graph row still yields the risk-change handoff, not a `ticket-lint` error handoff, with the real `ticket-lint.py` and a ticket file whose Risk disagrees with the row. A test covers it.
- [ ] A lint that exits 0 and prints a warning logs that warning and the pass continues; a test fails if the warning is dropped or if it blocks.
- [ ] Pre-existing tests keep their assertions.
- [ ] No INVARIANTS.md regressions

## Open questions

none
