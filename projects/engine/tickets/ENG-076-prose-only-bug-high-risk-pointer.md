# ENG-076: Point the prose-only Bug rule at the high-risk hotspot bar

- **Type**: Chore
- **Component**: agents
- **Milestone**: none
- **Priority**: low
- **Risk**: standard
- **Invariants**: none
- **Unverified assumptions**: none
- **LOC estimate**: 0 (one clause in each of four prompt/template texts; no business logic)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item "Prose-only Bug rule vs high-risk hotspot bar" (from the ENG-068 review)

## Context

The prose-only Bug rule lets a fix that is prompt prose stand in for the base-failing regression test, with no exception for a `high` risk ticket. Spec-gate item 16 (`agents/spec-gate.md`) holds a `high` ticket to a test that fails when its hotspot logic breaks and says logic living in text no test can run must move into code the text calls. A ticket author can follow the prose-only rule, write a prose-only high-risk Bug, and have spec-gate bounce it. Chore: no behavior the owner sees changes; this is prompt text only.

## Scope

Add a one-clause pointer to the prose-only rule in each place that states it, saying the rule does not exempt a `high` risk ticket from the hotspot bar of spec-gate item 16 (a `high` ticket whose fix is prose only takes the move-the-decision-into-code route). Places, found by grepping `prose` at `origin/main`:

- `agents/ticket.md`, the Bug bullet under "Explore first" (prose-only alternative).
- `templates/ticket.md`, the comment under Acceptance criteria that states the prose-only alternative.
- `agents/review.md`, the Bug entry under "By ticket Type".
- `agents/implementer.md`, the prose-only Bug paragraph in the regression-test steps; its report-format mention of a prose-only Bug needs no clause unless the implementer finds it states the rule.

Keep each clause to one short sentence in that text's existing style. Add a `CHANGELOG.md` entry under `## Unreleased`. No `REPO.md` field or state format changes, so no migration.

**Out of scope:** changing spec-gate item 16 or tech-lead's definition of Review focus; changing the prose-only rule for non-`high` tickets; any script change.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] Each of the four texts in Scope that states the prose-only Bug rule also states that a `high` risk ticket is still held to the spec-gate hotspot bar, so a prose-only fix is not enough there.
- [ ] The prose-only rule for a Bug that is not `high` risk reads as before: scenario criterion, base and changed prose quoted, no `regress-<id>` scratch checkout.
- [ ] Pre-existing tests keep their assertions; the change touches no script, and `python3 -m unittest discover -s tests/acceptance` still passes.
- [ ] `CHANGELOG.md` `## Unreleased` names the change.
- [ ] No INVARIANTS.md regressions

## Open questions

none
