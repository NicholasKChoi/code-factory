# ENG-165: Catch a Chore whose Scope changes owner-visible behavior before implementation

- **Type**: Chore
- **Component**: agents
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents; State upgrades are never skipped; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: none
- **LOC estimate**: 12 (one sentence in `agents/ticket.md` Write, one clause in `agents/spec-gate.md` Check, one CHANGELOG entry; prompt prose only)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #217

## Context

`agents/ticket.md` Write takes `Type` from the manager and states the Chore rule ("changes no behavior the owner sees"), but gives no action when a Chore's Scope contradicts it; `agents/spec-gate.md` Check has no item that compares Type with Scope. The mismatch is first caught by `agents/review.md` (Chore bullet: owner-visible change or an edited pre-existing assertion is a `contract` finding, NEEDS_SPEC), after implementation, which costs a full re-spec, implement and review cycle (ENG-142 review-4; three game-mvp tickets, one past two spec-gate passes). This ticket is the prevention side only; whether review should retype instead of bounce is a separate milestone item.

This changes factory prompt prose only, no runnable code and no behavior the owner of a product sees. Pre-existing tests keep their assertions.

## Scope

- `agents/ticket.md`, Write, the `Type` and `Milestone` bullet (the sentence about a Chore): when the manager's Type is Chore but, from what Scope would have to change, the change alters what the owner or a user sees (rendered output, a message, owner-visible script output) or must edit a pre-existing test assertion, the author does not write a Chore; it reports the mismatch, with the Type it should be (Bug when a decision makes today's behavior wrong, else Feature), as it already does for an oversized standalone ticket. Edit nothing else in the file; ENG-163 adds a separate bullet in the "Criteria hold whatever merges first" group.
- `agents/spec-gate.md`, Check: add to an existing item (item 13 "Correct as written" is a candidate) that a Chore whose Scope changes rendered output, a message, or a pre-existing assertion is a gap naming the Type it should be. Leave the `mechanical` definition under Report back unchanged: a retype changes which gates run (acceptance-test skips a Chore), so it is an unmarked gap, not one of the (a) to (c) fixes.
- `CHANGELOG.md` `## Unreleased`: one entry.
- Searched for what this makes untrue: the Chore rule is stated in `agents/review.md` (Chore bullet, a review-time check that stays as the backstop and already agrees), `templates/ticket.md` (Type comment), `commands/manage.md` (Chore budget and the Chore review condition), and `pipelines/standalone.md` and `pipelines/milestone.md` (which Type a Chore outline or backlog tag gets); none states what the ticket author does on a mismatch, so none becomes untrue and none needs an edit. No unit or acceptance test pins any of these statements (tests never assert prompt wording).

**Out of scope:** `agents/review.md` and any review-side retype; changing the manager's handling of a ticket agent's report; `templates/ticket.md`; `ticket-lint.py` (a Type check there would need the diff, which does not exist at spec time); tests of prompt wording.

## Diagrams

Prompt prose change in two agent files; no diagram required.

## Acceptance criteria

- [ ] `agents/ticket.md` Write says that when the manager's Type is Chore and Scope would change owner-visible output, a message, or a pre-existing test assertion, the author reports the mismatch with the Type it should be (Bug or Feature) and does not write a Chore ticket.
- [ ] `agents/spec-gate.md` Check says a Chore whose Scope changes rendered output, a message, or a pre-existing assertion is a gap that names the correct Type, and the `mechanical` definition is unchanged.
- [ ] The two statements agree with `agents/review.md`'s Chore bullet on what makes a change not a Chore (an owner-visible behavior change or an edited pre-existing assertion); `agents/review.md` is untouched.
- [ ] Both edits are prose only: the diff touches no script and no test, and `bash -n` and the repo lint command still pass.
- [ ] `CHANGELOG.md` `## Unreleased` has an entry for the new author and spec-gate rule.
- [ ] No INVARIANTS.md regressions

## Open questions

none
