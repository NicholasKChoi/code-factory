# ENG-127: A change that needs an exception to a cross-file rule designs it out or scripts it, spec-gate flags a prose exception, simplify keeps rule sentences

- **Type**: Chore
- **Component**: agents
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents (`agents/**`, `commands/**`: the ticket agent's Write rule, spec-gate's new item, and the Batch gate's simplify brief must state the same rule)
- **Unverified assumptions**: none
- **LOC estimate**: 25 (one bullet in `agents/ticket.md` Write plus its Lint item range, one item in `agents/spec-gate.md` Check, one clause in the `commands/manage.md` Batch gate simplify brief, one CHANGELOG entry; prose only)
- **Depends on**: ENG-126
- **On merge**: none
- **Source**: GitHub issue #173; discovery standalone 2026-11-21

## Context

A change that needs an exception to a rule stated in other sections or files is written as a prose "except" or "but" clause, and each reader follows only the statement it loads, so the exception has to be copied beside every statement of the rule; tickets miss copies, review finds contradictions, and simplify deletes the copies as restatements (the retro of 2026-11-21 cites several bounced tickets of this project). The cure is to remove the need for the exception or move the decision into a tested script the prose calls, and to keep a rule sentence in one reader's file from being trimmed because another file says the same. The change is prose only; no behavior the owner sees changes.

## Scope

Pre-existing tests keep their assertions (no code changes; no test pins agent or command wording).

1. `agents/ticket.md` Write: add a bullet that when the change needs an exception to a rule stated in another section or file, the author first removes the need (changes the design so the rule holds), or moves the decision into a script whose header states the contract and whose tests cover both branches, so the prose only calls the script. Only when neither is possible does Scope list every statement of the rule (search `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`) and edit each. A waiver or exception that a later gate cannot honor is never offered. Place it beside the existing bullet about logic that lives in text no test can run, which it must agree with.
2. `agents/ticket.md` Lint: the sentence that sends a `low` ticket through "items 1 to 15" of spec-gate's Check also covers the new item that applies to every risk tier (and still skips the `high`-only item 16).
3. `agents/spec-gate.md` Check: a new item after item 16 that applies to every risk. For each exception clause (`except`, `but`, `unless`, `exception`) the ticket adds against a rule stated elsewhere, the ticket designs it out, moves the decision into a tested script, or lists and edits every statement of the rule; otherwise it is a gap. Fix any statement in the file that counts or ranges over the items (for example a line saying which items a risk tier runs) so it stays true.
4. `commands/manage.md` Batch gate step 2 (the simplify brief), the clause "never undoing a style-source or LESSONS rule": add that simplify never deletes or merges a sentence in `agents/`, `commands/`, `pipelines/`, or `references/` that states a rule, an exception, or a pointer to one, because a copy in another reader's file is that reader's only statement of it.
5. Doc check: grep `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, and `templates/` for other places that list spec-gate's items or the simplify brief's limits (examples to read: `docs/guide.md` on spec-gate and BATCH, `agents/ticket.md` Lint) and make each agree. This ticket does not edit the Subagents launch-rule paragraph or Rebases in `commands/manage.md` (siblings ENG-122 and ENG-123 edit those), so it does not depend on them.
6. `CHANGELOG.md` `## Unreleased`: one entry.

**Out of scope:** removing any existing exception from the prompts (the Question board retro exception contradicted by `docs/guide.md`, the manager-lock exception, and similar become their own items); the `lock.sh acquire --wait` design; spec-gate's other items; scripts and tests.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `agents/ticket.md` Write tells the author to design an exception out or move its decision into a tested script before writing a prose exception, to list and edit every statement of the rule (searching the five named directories) only when neither is possible, and never to offer a waiver a later gate cannot honor. Prose-only scenario: a ticket whose change needs "except in a drive pass" against a rule stated in two files; the base Write gives no instruction beyond the generic doc-grep bullet, the changed bullet makes the author first try to remove the need or script the decision.
- [ ] `agents/spec-gate.md` Check has an all-risk item that makes an unaddressed added exception clause a gap, and `agents/ticket.md` Lint's item range includes it for `low` tickets; no statement in `agents/`, `commands/`, `pipelines/`, or `docs/` about which spec-gate items run contradicts the added item (checked by reading, since wording is not tested).
- [ ] `commands/manage.md` Batch gate step 2 tells simplify never to delete or merge a sentence in `agents/`, `commands/`, `pipelines/`, or `references/` that states a rule, an exception, or a pointer to one. Prose-only scenario: a trim that deletes the second of two sentences stating the same rule in two different files; the base brief allows it as a restatement, the changed brief forbids it.
- [ ] `CHANGELOG.md` `## Unreleased` has an entry for the change.
- [ ] Pre-existing tests keep their assertions and pass; `commands.lint` passes.
- [ ] No INVARIANTS.md regressions

## Open questions

none
