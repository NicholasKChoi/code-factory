# ENG-216: Ticket author names the property and mechanism behind a visual-state criterion

- **Type**: Chore
- **Component**: agents
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: none
- **LOC estimate**: 15 (prose in `agents/ticket.md` Write and "Check criteria you can run")
- **Depends on**: ENG-213, ENG-214
- **On merge**: none
- **Source**: GitHub issue #294

## Context

`references/common.md` Tests tells a test of a visual state to assert what the user sees, but that rule never reaches the ticket author who writes the criterion the test must meet. Five spec-gate re-specs in another project (a criterion with no observable, a mechanism that does not set the named property, a library default the criterion ignored, a criterion contradicted by the ticket's own Unverified assumptions, a Scope number that cannot meet a criterion) share this cause, and `agents/ticket.md` "Check criteria you can run" compares criteria against Scope only for searches, diffs, and quoted code.

## Scope

Prose-only change to `agents/ticket.md`; it changes no behavior an owner sees and no script.

- Write section, after the "Acceptance criteria are observable and testable" bullet: add a rule that a criterion about a visual state (hidden, not displayed, mirrored, rotated, a font, a fit within a viewport) names the property a test reads (a computed style property, visibility, a bounding box, the loaded font faces) and the mechanism Scope uses to produce it. The writer checks that mechanism against the dependency's docs or source at the pinned version: which property a utility or class sets, what a loader or library adds by default. A size or count Scope dictates is checked against the criterion it must satisfy, with the arithmetic written in Scope.
- Write section, Unverified assumptions bullet: say that what the reading of the dependency shows is applied to the criteria, not only listed.
- "Check criteria you can run": add that each criterion is read against the ticket's own Unverified assumptions and Scope's numbers, and a criterion one of them makes impossible contradicts it and is fixed.
- Statements to check for agreement (edit only if one disagrees with the new rule): `agents/acceptance-test.md` ("a criterion that names a visual state asserts it as rendered") and `agents/review.md` (the UI inspection step that compares computed styles). `references/common.md` Tests holds the same rule and is not edited. `agents/spec-gate.md` states no visual-state rule and gets none.

**Out of scope:** `agents/spec-gate.md` checklist items, `agents/implementer.md`, any `agents/review.md` change beyond a one-line fix of a disagreement, the `references/` files (siblings ENG-217 and ENG-213 own those), `scripts/ticket-lint.py`.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] Prose-only Chore: pre-existing tests keep their assertions and no script changes.
- [ ] Input scenario: a ticket whose criterion says a banner is "not rendered" under reduced motion while Scope uses a class that only stops animation. The corrected `agents/ticket.md` Write prose tells the writer to name the property a test reads (visibility or a computed style) and to check that the Scope mechanism sets it, so the criterion is rewritten or the mechanism changed; the base prose names no such step. The implementer's report quotes the base sentence (file and base SHA) and the changed sentence.
- [ ] Input scenario: a ticket whose Unverified assumptions say a utility sets property A while a criterion asserts property B, or whose Scope row height cannot fit the criterion's viewport at the stated count. The corrected "Check criteria you can run" prose tells the writer to read each criterion against Unverified assumptions and Scope's numbers and fix the contradiction; the base prose checks only searches, diffs, and quoted code. The report quotes base and changed text.
- [ ] `agents/acceptance-test.md` and `agents/review.md` agree with the new rule. (respec 1)
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-12-01

- Scope wrongly said `agents/spec-gate.md` already states the visual-state rule; it does not.
- Scope now names `agents/acceptance-test.md` and `agents/review.md` as the statements to check for agreement, and no longer says `agents/` broadly.
- Depends on stays ENG-213, ENG-214, as the graph row has it: those tickets were set from the earlier broad `agents/` match, and the dependency is kept so this ticket waits for them rather than overlapping their `agents/` edits.
