# ENG-216 implementer report

- Ticket: ENG-216, branch eng-216-ticket-visual-criteria-property-mechanism, tip 36e40d2d7da96410234958f00a6d224a20eb68ef
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-216-ticket-visual-criteria-property-mechanism
- Base: origin/main a35f027ee276b0b7b4f0cf8f54c6d5116f9878d8 (ENG-213 and ENG-214 are integrated and in base).

## Files touched

- `agents/ticket.md`: new Write bullet on visual-state criteria; Unverified assumptions bullet extended; new "Check criteria you can run" bullet.

## Tests

Prose-only Chore; no script changed, no tests added or edited. Lint and unit were not run (no code, no script touched). Acceptance not run.

## Base vs changed prose (base a35f027)

- Scenario 1 (banner "not rendered", Scope uses an animation-only class). Base `agents/ticket.md` line 156-157, the whole rule: "Acceptance criteria are observable and testable. "Handles errors correctly" is not a criterion; ..." `git show origin/main:agents/ticket.md | grep "visual state"` finds 0 lines, so the base names no property or mechanism step.
  Changed (Write section): "A criterion about a visual state (hidden, not displayed, mirrored, rotated, a font, a fit within a viewport) names the property a test reads (a computed style property, visibility, a bounding box, the loaded font faces) and the mechanism Scope uses to produce it. Check that mechanism against the dependency's docs or source at the pinned version: which property a utility or class sets, what a loader or library adds by default. A class that only stops an animation does not make a banner "not rendered". A size or count Scope dictates is checked against the criterion it must satisfy, with the arithmetic written in Scope."
- Unverified assumptions bullet, added: "Apply what the reading shows to the criteria and Scope, not only to this list."
- Scenario 2 (assumption says property A, criterion asserts B; row height vs viewport). Base "Check criteria you can run" checks only searches, diffs, quoted code, and mutation criteria.
  Changed, new bullet: "Read each criterion against the ticket's own `Unverified assumptions` and the numbers in Scope (a row height, a count, a size). A criterion one of them makes impossible (the assumption says a utility sets property A while the criterion asserts property B; the rows cannot fit the viewport at the stated count) contradicts it: fix the criterion or Scope."

## Agreement check

- `agents/acceptance-test.md:60` ("a criterion that names a visual state asserts it as rendered (common.md, Tests)") agrees; not edited.
- `agents/review.md:61` ("compares the computed styles of states the ticket distinguishes") agrees; not edited.
- `references/common.md` and `agents/spec-gate.md` untouched.

## Doc claims

Each added sentence is a rule instruction to the ticket agent; none states code behavior. The "class that only stops an animation" sentence is an example, not a claim about a specific library.

## Mutation checks

None: no tests, rows, or assertions added or changed (prose-only).

## Invariant check

Rules agree across agents: upheld (acceptance-test and review checked, agree). Merging stays gated: no gh calls added. Plugin paths: no paths added.

## Unverified assumptions added

none

## Out-of-scope findings

none

## Verdict
verdict: needs_review
tip: 36e40d2d7da96410234958f00a6d224a20eb68ef
