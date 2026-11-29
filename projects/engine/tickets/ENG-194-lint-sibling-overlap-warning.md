# ENG-194: Warn in ticket-lint when two open sibling tickets name the same file without a dependency

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents; Merging stays gated
- **Unverified assumptions**: none
- **LOC estimate**: 60 (a sibling scan and reachability walk in `scripts/ticket-lint.py`, a rule paragraph in `agents/ticket.md`, `--graph` added to two lint calls in `commands/manage.md`)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #262

## Context

Two open tickets that edit one file but do not depend on each other run as parallel tasks and conflict at merge. In another project this happened twice (the owner ruled on the conflict both times), because the writer judged each overlap too small to serialize and nothing flagged it, including a re-spec that added the overlap after the sibling was in flight.

### Cause

`agents/ticket.md` (Explore) says to set `Depends on` to a sibling "when both tickets change the same section", which leaves the judgment to the writer, and no script checks it. `scripts/ticket-lint.py` (`lint`, `scope_paths`) never compares one ticket's Scope paths with another ticket's, and the manager's Rework and Re-spec lint calls in `commands/manage.md` run it without `--graph`, so even a sibling check there could not tell open tickets from integrated ones. The existing tests (`tests/acceptance/test_ticket_lint_spec.py`) lint one ticket at a time, so none exercises a pair.

Docs: `agents/ticket.md` Explore

## Scope

- `scripts/ticket-lint.py`: add the warning rule `sibling-overlap`, active only with `--graph` (a graph row gives each ticket's status). For the linted ticket, take its Scope paths (`scope_paths`, before `**Out of scope:**`) and compare them with the Scope paths of every other file in the same `tickets/` directory whose id has a graph row with a status outside `DONE`. For each shared path where neither ticket's `Depends on` reaches the other, directly or through other tickets' `Depends on` fields, print a warning naming both ids and the file. It does not need `--spec`, since the Rework and Re-spec calls run without it. A sibling without a graph row, or with a done status, is ignored. Add the rule to the header's rule list.
- `commands/manage.md`: the Rework step's and the post-re-spec ticket-lint calls pass `--graph "$PROJECT_DIR/TASK-GRAPH.md"` so a re-spec that adds an overlap is warned.
- `agents/ticket.md`: in Explore, the Depends-on sentence for siblings states that editing or appending to the same file as an open sibling counts as the same section however small the edit, that a re-spec which adds such an overlap sets `Depends on` too, and that the lint warns `sibling-overlap`; a warning left standing is explained in the report.
- Tests: new cases in `tests/acceptance/test_ticket_lint_spec.py` or a new `tests/acceptance/test_ticket_lint_siblings.py` on `ScratchCase`. Every existing lint test keeps its assertions (respec 1).
- Search covered: `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `README.md` for the Depends-on sibling rule; only `agents/ticket.md` states it.

**Out of scope:** making the warning an error; reading branch diffs (Scope paths only); the `Depends on` column of the graph (ticket files are the source); changing how the manager orders tasks.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] With `--graph`, two open tickets (graph status not integrated, superseded, or discarded) whose Scope names the same file and neither of which depends on the other produce a `sibling-overlap` warning that names both ids and the file, and the exit code stays 0. A regression test covers this; at the base no such warning exists, so it fails there.
- [ ] No warning when either ticket's `Depends on` names the other, and none when the dependency is indirect (A depends on B, B depends on C, A and C share a file). A test covers the direct and the indirect case, in both directions.
- [ ] No warning when the sibling's graph row is integrated, superseded, or discarded, or when the sibling has no row. A test covers a sibling that shares a file with the linted ticket and whose graph row is each of integrated, superseded and discarded (no warning), and the same sibling with an open status (one warning) (respec 1).
- [ ] No warning when the two tickets name different files, and a path named only after `**Out of scope:**` does not count. A test covers both.
- [ ] Without `--graph` the rule does not run and prints nothing.
- [ ] A re-spec that adds the shared file to a ticket whose sibling already names it is warned when the ticket is linted alone (a single ticket path, not a directory).
- [ ] The Depends-on sibling rule in `agents/ticket.md` states that the same file counts as the same section, and that rule is stated only there; the Rework and re-spec lint calls in `commands/manage.md` pass `--graph`. Review reads both against the script.
- [ ] Pre-existing lint tests keep their assertions.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-29

- Underspecified: the Tests line named an existing test file that never passes `--graph`, and criterion 3 was circular.
- Changed: Tests line states the rule only; criterion 3 names the status cases and the open-status control.
- Branch work: none yet; nothing to preserve.

## Rework 1 - 2026-11-29 (review, text)

Findings: review-6 at tip a62bdfa; one text finding, every criterion otherwise passed.

### Required fixes

- [ ] scripts/ticket-lint.py:45 - (text) replace "Each pair is reported once per run." with "Each pair is reported once per shared file per run."
