# ENG-186 ticket report 12 (re-spec 3)

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-186-enforce-context-cap-with-agent-hook.md`

## Summary

ENG-186, "Enforce the drive-pass context cap with a PreToolUse hook on agent launches". Bug, component scripts, Milestone none, Risk standard, about 115 LOC, Depends on none. Re-spec 3 folds in review 9's NEEDS_SPEC and implementer 11. The fix takes review 9's option (a): `ticket` comes out of the hook's deny set. The deny set is now defined by one rule: an agent is in it only when every launch of it, if denied and the pass ends, leaves state that a later pass resumes. That state is a graph row's status, an RCA that is `investigating` or `waiting`, an answered board item (deleted only after routing), or the milestone step record.

I checked the other eight agents against that rule. Here is what I found:
- **implementer, review, acceptance-test, docs**: launched from graph row status in `run` steps. A denial leaves the row resumable.
- **spec-gate**: same as above, except at one point, the debug CONFIRMED step. There spec-gate is launched before the debug branch is deleted and before the RCA `Ticket` line is written. A denial at that launch would leave the `debug/<id>` branch forever (`checkout.sh clean` keeps debug branches) and the `Ticket` line empty. Scope now moves that cleanup ahead of spec-gate in `pipelines/debug.md`. This is prose only, with an input-scenario criterion.
- **designer, planner**: every launch is a milestone-stage checkpoint or an answer routing that leaves the board item answered.
- **debugger**: every launch is `check debug`, and its RCA stays `investigating` or `waiting`.

The `manage.md` hook paragraph and the hook header must no longer claim that the checkpoint rules or their no-check points are untouched. They must say instead that the hook can deny at a no-check point, and only for agents whose denial leaves resumable state.

Criteria changed (respec 3):
- 2: ticket, with and without the prefix, is allowed over the cap, and a test fails if it is denied.
- 3 (new): the debug.md prose scenario.
- The docs criterion.

Out of scope now names option (b): making a `confirmed` RCA with no `Ticket` line resumable. That gap exists today without the hook, when a pass crashes between CONFIRMED and the ticket launch. It may be worth a backlog item.

Branch work that still stands:
- `drive-loop.sh` and its tests
- the fail-open, sub-agent, cap-off, and driver-args work

Branch work that changes:
- the guard's `ticket` case entry and its header
- the denied and allowed test tables
- the manage.md paragraph
- the debug.md edit, which is new

## Diagrams

The existing component flowchart is kept. No state-machine diagram: the debug.md change only reorders steps in prose.

## Open questions

None. Option (a) fits without owner input.

## Overlap / lint

`ticket-lint.py --graph --spec` reports no errors. Warnings left standing:
- **sibling-overlap with ENG-180, 183, 184, 185, 193, 195, and 198** on `commands/manage.md` and `docs/guide.md`. Both files are REPO.md `hubFiles`, the edits are in different sections, and the rebase agent resolves these conflicts mechanically.
- **review-only on criterion 3**: this criterion is on `pipelines/debug.md` prose that no test can run, so its review-checked form is allowed.

I removed two mentions that made the lint report an overlap with ENG-195 (`scripts/next.sh`, `checkpoint.json`). They were pointers, not edits.

Self-check (spec-gate items) skipped: the Risk is standard, so spec-gate runs it.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-186-enforce-context-cap-with-agent-hook.md
risk: standard
questions: 0
