# ENG-165: Catch a Chore whose Scope changes owner-visible behavior before implementation

- **Type**: Chore
- **Component**: agents
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents; State upgrades are never skipped; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: none
- **LOC estimate**: 30 (prose only: the Chore sentence in `agents/ticket.md` Write and one step in its Re-spec mode, one clause in `agents/spec-gate.md` item 13, one clause each in `pipelines/standalone.md` `## ticket` and `commands/manage.md` Re-spec route, one CHANGELOG entry)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #217

## Context

`agents/ticket.md` Write takes `Type` from the manager and states the Chore rule ("changes no behavior the owner sees"), but gives no action when a Chore's Scope contradicts it, and `agents/spec-gate.md` Check has no item that compares Type with Scope, so the mismatch is first caught by `agents/review.md` (Chore bullet, NEEDS_SPEC) after implementation (ENG-142 review-4; three game-mvp tickets). A rule that only reports the mismatch leaves it with no handler: the manager's ticket stages (`pipelines/standalone.md` `## ticket`, `pipelines/milestone.md` `## 3 tickets`) add a `draft` row for any report that is not "over ~400 lines or needing a design", and a re-spec has no leave to change `Type`, so a spec-gate or review Type finding loops through needs_spec (ENG-165 review-4). This ticket lets the ticket author fix the Type itself where a correct Type exists, and routes the one case with no standalone Type through paths the manager already has.

This changes factory prompt prose only, no runnable code and no behavior the owner of a product sees. Pre-existing tests keep their assertions.

## Scope

- Where Type is read today (grounding, no edit): the graph row has no Type column; every later step reads `Type` from the ticket file (`scripts/run-pass.py` `ticket_type` for the chore budget and the acceptance-test skip, `scripts/pr.sh` for the PR badge). `scripts/ticket-lint.py` requires a Bug to have Milestone `none` and a Feature to name a milestone. So a ticket file whose Type the author corrected is picked up by every later step without a manager change, and the corrected Type must respect the lint's Milestone pairing.
- `agents/ticket.md`, Write, the `Type` and `Milestone` bullet: replace the branch's Chore-mismatch sentence (which reports the mismatch and writes no ticket) with this rule. When the manager's Type is Chore but Scope would change what the owner or a user sees (rendered output, a message, owner-visible script output) or must edit a pre-existing test assertion, the Chore is wrong and the author decides the Type itself:
  - Milestone `none`, and the change corrects behavior that is wrong today: write the ticket as a Bug, under every Bug rule (cause in Context, regression test or prose-only scenario criterion, `Docs:` line).
  - Milestone `none`, and the change adds new behavior: there is no standalone Type for it (a Feature names a milestone). It is a standalone ticket that needs a design decision, reported instead of written under the existing sentence of the same bullet, so `pipelines/standalone.md`'s existing "needing a design" path handles it (no row, ticket file deleted, triage question recommending milestone). The rule must make the report fall into that existing category, not a new kind of report.
  - A milestone ticket: write it as a Feature with the same Milestone.
  - The report states the retype: the launch Type, the written Type, and the Scope change that forced it.
  Keep the bullet's other sentences; ENG-163 adds a separate bullet in the "Criteria hold whatever merges first" group, which this ticket does not touch. Wrap the new lines at the file's existing width (about 100 columns; review-4 found the branch's lines at about 110 and 150).
- `agents/ticket.md`, Re-spec mode, step 3: a finding that the ticket is not a Chore (a spec-gate gap naming the Type, a review NEEDS_SPEC from its Chore check) is folded in by the Write rule above, so the re-spec rewrites the ticket with the corrected Type instead of reporting the mismatch. The one exception: a standalone ticket whose finding shows it adds new behavior gets an Open question marked `owner` that offers only choices a re-spec can carry out (narrow Scope to what changes no visible behavior, or treat today's behavior as wrong and retype to Bug), and keeps its Type until answered.
- `agents/spec-gate.md`, Check, item 13 "Correct as written": revise the branch's clause so it names the same kinds of change as the `agents/ticket.md` rule (it now leaves out owner-visible script output) and the Type the gap names follows the same pairing: Feature for a milestone ticket, Bug for a standalone ticket that corrects wrong behavior, and a gap marked `owner` for a standalone ticket that adds new behavior. Every other such gap stays unmarked (not `mechanical`). Leave the `mechanical` definition under Report back unchanged: a retype changes which gates run (acceptance-test skips a Chore), so it is not one of the (a) to (c) fixes.
- `pipelines/standalone.md`, `## ticket`, the paragraph "After a ticket agent returns for a Bug ticket ... file each `## Proposed docs item`": it must say the Bug test reads the Type in the ticket file the agent wrote, not the launch Type, so a `(standalone chore)` item the author retyped to Bug still gets its proposed docs item filed. Do not edit the "When the ticket agent reports the item as over ~400 lines or needing a design" paragraph or the Sibling paths bullet; ENG-150 rewrites both, and the new-behavior case reaches them as "needing a design" with no edit.
- `commands/manage.md`, `### Re-spec route`, the sentence "For a Bug ticket, each time the ticket agent returns a re-spec report ... file each `## Proposed docs item`": the same clarification, the Type in the ticket file as the re-spec left it.
- `CHANGELOG.md` `## Unreleased`: rewrite the branch's entry to the end state (the author retypes a mismatched Chore; the new-behavior standalone case is reported as needing a design on a new launch and is an owner question on a re-spec; spec-gate's item 13 gap; the manager's Bug checks read the ticket file's Type), then reread it against the whole branch diff.
- Searched for statements this makes untrue or that state the same rule (agents/, commands/, pipelines/, references/, docs/, README.md, templates/, tests/):
  - edited above: `agents/ticket.md` Write ("`Type` and `Milestone` come from the manager"), `agents/spec-gate.md` item 13, `pipelines/standalone.md` `## ticket` Bug paragraph, `commands/manage.md` Re-spec route Bug sentence.
  - agree and stay unchanged: `agents/review.md` Chore bullet (its NEEDS_SPEC now ends in a re-spec retype, not a loop); `pipelines/standalone.md` `## ticket` and `pipelines/milestone.md` `## 3 tickets` launch Types ("Type Bug for `(standalone bug)`, Chore for `(standalone chore)`", "Type Feature, or Chore for an outline that changes no visible behavior"), which state the launch Type and stay true; `pipelines/debug.md` (launches Type Bug, which this rule never changes); `templates/ticket.md` Type and Milestone comments (which this rule follows); `commands/manage.md` Chore budget and the Chore review condition (they read the ticket file); `README.md` and `docs/guide.md` (describe a chore as changing nothing you see; no statement of who sets Type).
  - No unit or acceptance test pins any of these statements (tests never assert prompt wording); `tests/acceptance/test_pr.py` and the run-pass tests read a fixture ticket's Type and are unaffected.

**Out of scope:** `agents/review.md` and any review-side retype; `pipelines/milestone.md` (its launch and row steps need no change: the written ticket carries the Type); the standalone.md "over ~400 lines or needing a design" paragraph and Sibling paths bullet (ENG-150); `templates/ticket.md`; `ticket-lint.py` (a Type check there would need the diff, which does not exist at spec time); a manager route for discarding a started standalone ticket; tests of prompt wording.

## Diagrams

```mermaid
flowchart LR
  M[manager: ticket stage or re-spec] -- launch Type Chore --> T[ticket agent]
  T -- "ticket file, Type Bug or Feature (retyped)" --> M
  T -- "new launch, standalone, new behavior: reported as needing a design, no ticket" --> M
  T -- "re-spec, standalone, new behavior: Open question owner" --> M
  S[spec-gate] -- "item 13 gap naming the Type (owner for standalone new behavior)" --> M
  R[review] -- "NEEDS_SPEC: not a Chore" --> M
  M -- "reads Type from the ticket file (Bug: file Proposed docs item)" --> F[(ticket file)]
```

## Acceptance criteria

- [ ] (respec 1) Scenario, new launch: a `(standalone chore)` item whose Scope must change a message the owner sees because today's message is wrong. The changed `agents/ticket.md` Write makes the author write the ticket with Type Bug and Milestone `none` under the Bug rules, and its report names the launch Type, the written Type, and why. The base prose writes a Chore.
- [ ] (respec 1) Scenario, new launch: a `(standalone chore)` item whose Scope adds owner-visible output that is not a fix. The author writes no ticket and reports it in the existing "needs a design decision" category, which `pipelines/standalone.md`'s unchanged "over ~400 lines or needing a design" paragraph handles (no row, no BACKLOG.md item lost to a row without a ticket file).
- [ ] (respec 1) Scenario, new launch: a milestone outline launched as Chore whose Scope changes rendered output. The author writes the ticket with Type Feature and the same Milestone.
- [ ] (respec 1) Scenario, re-spec: a Chore ticket in `needs_spec` on a spec-gate item 13 gap or a review "not a Chore" NEEDS_SPEC. The changed Re-spec mode makes the author rewrite the ticket with the corrected Type (Bug for a standalone fix, Feature for a milestone ticket), so the next spec check sees a non-Chore ticket and the finding does not recur; for a standalone ticket that adds new behavior, the ticket gets an Open question marked `owner` whose choices a re-spec can carry out. The base prose has no leave to change Type.
- [ ] (respec 1) `agents/spec-gate.md` item 13 states the gap with the Type it names per the same pairing, marked `owner` only for a standalone ticket that adds new behavior and otherwise unmarked, and the `mechanical` definition under Report back is unchanged.
- [ ] (respec 1) `pipelines/standalone.md` `## ticket` and `commands/manage.md` Re-spec route decide "Bug ticket" from the Type in the ticket file the agent wrote, so a Chore retyped to Bug with `Docs: none` gets its `## Proposed docs item` filed.
- [ ] (respec 1) `agents/ticket.md` and `agents/spec-gate.md` name the same kinds of change that make a ticket not a Chore, and both agree with `agents/review.md`'s Chore bullet (an owner-visible behavior change or an edited pre-existing assertion); `agents/review.md` is untouched.
- [ ] (respec 1) The implementer's report quotes, for each scenario above, the base prose (file and base SHA) and the changed prose that decides it.
- [ ] All edits are prose only: the diff touches no script and no test, and the repo lint command still passes.
- [ ] (respec 1) `CHANGELOG.md` `## Unreleased` has one entry that describes the branch's end state.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-27

- Underspecified: the ticket made the author report a mismatch and write nothing, but put the manager's handling out of scope; no pipeline handles that report, and a re-spec had no leave to change Type, so a Type gap looped (review-4). Spec-gate-2's note to name item 13 is folded in.
- Changed: the author now retypes a mismatched Chore itself (Bug standalone, Feature in a milestone), reports a standalone new-behavior Chore as needing a design on a new launch and as an owner question on a re-spec; spec-gate's gap follows the same pairing; the standalone pipeline and the Re-spec route read the ticket file's Type for their Bug checks.
- Still stands on `eng-165-chore-type-mismatch`: the spec-gate item 13 placement; the ticket.md sentence's location in the Type bullet (its content is rewritten); the CHANGELOG entry position (its text is rewritten).
