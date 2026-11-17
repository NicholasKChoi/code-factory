# ENG-068 ticket report 2 (re-spec 1)

**File**: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-068-spec-gate-untested-hotspot-bar.md

## Summary

"Hold a high-risk ticket to tech-lead's untested-hotspot bar at spec-gate and ticket" (Chore, component
`agents`, Milestone none, Risk standard, ~25 prose lines in `agents/spec-gate.md` Check and
`agents/ticket.md` Write, Depends on ENG-067). Re-spec 1 folds in the spec-gate-1 findings and the
manager's decisions:
- Gap 1: the waiver option is gone. For logic in text no test can run, the only proposed fix is to
  move the decision into code with a test on that code. `agents/tech-lead.md` stays unchanged and has
  no waiver mechanism.
- Gap 2: the set is every entry tech-lead would write under Review focus. The ticket cites
  `agents/tech-lead.md` "Merge risk and review focus" and Untested hotspots. The three classes are
  now examples that do not bound the set.
- ENG-067 ordering: Depends on is now ENG-067. Context says the ticket applies after ENG-067 merges
  and that the implementer re-reads `agents/ticket.md` at the ENG-067 tip. ENG-067 has no branch yet
  (draft), and its Scope edits only Explore first, so the Write bullet this ticket targets is
  unchanged at the base.

Criteria 2-6 are tagged `(respec 1)`. Criterion 6 is new: ENG-067's Explore first edits must survive.

## Other changes

- **Invariants**: changed from `none` to "Rules agree across agents". Its `Paths: agents/**` matches,
  and it guards exactly the spec-gate/ticket/tech-lead agreement this ticket depends on.
- **Priority**: changed from `standard` (not a valid template value) to `medium`.

## Checks

- ticket-lint: exit 0, no errors.
- Diagrams: none (single-component, no control loop).

## Open questions

None.

## Overlap

- ENG-067 also edits `agents/ticket.md` (a different section) and `CHANGELOG.md`. ENG-068 is now
  serialized after it through Depends on, so neither throws the other's work away.
- The TASK-GRAPH row already lists ENG-067 in its depends column.

No scratch checkout was used.
