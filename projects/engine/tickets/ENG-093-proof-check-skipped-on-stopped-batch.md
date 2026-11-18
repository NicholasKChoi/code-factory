# ENG-093: State that a stopped simplify batch runs no proof check

- **Type**: Chore
- **Component**: commands
- **Milestone**: none
- **Priority**: low
- **Risk**: low
- **Invariants**: Rules agree across agents
- **Unverified assumptions**: none
- **LOC estimate**: 10 (prose in `commands/manage.md` Batch gate step 2, plus one CHANGELOG bullet; no code)
- **Depends on**: none
- **On merge**: none
- **Source**: ENG-088 review 11

## Context

Batch gate step 2 (`commands/manage.md`) says a failed `git rebase --onto` reported by simplify stops the batch: its tasks stay `tested`, nothing is pushed, the cause goes under Needs you. The **Proof check** paragraph below it says to run `scripts/simplify-proof.sh` "after each simplify run" and never says it is skipped on a stopped batch. A reader can run the check on the stopped run's report, get exit 3 (`relaunch`), and relaunch simplify over a batch that already stopped. The intended rule is that stop wins: a stopped batch runs no proof check and no relaunch. Prose only; no behavior the owner sees changes, since the stop rule already exists.

## Scope

- `commands/manage.md`, Batch gate step 2, Proof check paragraph: add the rule that a batch stopped by a failed simplify rebase (including a failed `checkout.sh fetch` or rebase in the relaunch) runs no proof check, so stop wins over a `relaunch` the script would have returned. Say what is still recorded on that path (the tips), consistent with the existing stop wording. Do not change the script's exit codes or any other step.
- `CHANGELOG.md`, `## Unreleased`: add one bullet for the clarification.
- No existing test depends on this prose; no test edits.

**Out of scope:** `scripts/simplify-proof.sh` (a sibling ticket changes it), any change to the stop or relaunch rules themselves, other manage.md steps.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] Chore: no script or test changes; pre-existing tests keep their assertions.
- [ ] `commands/manage.md` Batch gate step 2 states that a batch stopped by a failed simplify rebase runs no proof check and that stop wins over `relaunch`; it does not contradict the existing Exit 3/Exit 4 lines or the "stops the batch as above" relaunch wording.
- [ ] `CHANGELOG.md` `## Unreleased` has a bullet describing the clarification.
- [ ] No INVARIANTS.md regressions

## Open questions

none
