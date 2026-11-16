# Let an owner-approved small behavior change be a standalone ticket without a Type the template forbids

Confidence: low (three tickets, one cause, but the fix changes what Type means to several readers and
they have not all been traced). Source: engine retro 2026-11-16, pattern 5.

## Problem

`templates/ticket.md`: a Chore is "no behavior the owner sees changes", and "a Feature never is"
Milestone `none`. The standalone pipeline types every `(standalone chore)` item as Chore. A small,
owner-approved behavior change that arrives as a GitHub issue or a triage answer fits neither rule, and
the gates disagree about it:

- ENG-039: review bounced a branch whose code passed, "for the ticket type only" (Chore changed
  owner-visible behavior). Re-spec 2 retyped it Bug and added a regression criterion and the
  acceptance-test gate.
- ENG-059 (from issue #99): review returned NEEDS_SPEC to retype it Feature; `ticket-lint.py` then
  refused Feature with Milestone `none`; the manager filed Q62; the owner answered "keep it a standalone
  Chore and approve the behavior change"; Re-spec 4 undid Re-spec 3.
- ENG-051 (from issue #85): the Type was questioned by the ticket author, spec-gate 1 and 2, review 1,
  and tech-lead 1. The manager told spec-gates 3 to 8 not to flag it ("Type Chore with Milestone none is
  not flagged, as instructed").

## Suggested edit (direction; needs a reader trace first)

Pick one and apply it to `templates/ticket.md`, `agents/ticket.md` (Write, the Chore sentence),
`agents/review.md` (By ticket Type), `scripts/ticket-lint.py`, `pipelines/standalone.md`, and the triage
options in `commands/manage.md` Backlog intake:

- (a) Allow `Type: Feature` with `Milestone: none` when the ticket is under the standalone size bound,
  needs no design decision, and its Source is an owner-approved item (a triage answer or a GitHub
  issue). Triage gains a "standalone feature" option. Review and acceptance-test treat it as a Feature.
- (b) Keep the types and widen Chore: "no behavior the owner sees changes, or a change the owner
  approved in the Source item"; Scope states the visible change and review does not flag the Type.

Before filing as ready to build, grep `agents/`, `commands/`, `pipelines/`, and `scripts/` for every
reader of `Type` (acceptance-test skip rules, the chore budget, Auto-merge risk, the Bug regression
rule) and say what each does with the new case.

## Would it have stopped each occurrence

Either option gives ENG-051 and ENG-059 a valid Type at ticket time, so no gate raises it and Q62 is
not asked. ENG-039 was a defect fix and Bug was right; option (a) or (b) only removes the review bounce
if the item had been triaged as a bug, so count it as partly covered.
