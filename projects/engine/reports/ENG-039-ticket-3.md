# ENG-039 ticket report 3 (re-spec 2)

- File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-039-stale-body-head-and-pass-change.md
- Lint: `ticket-lint.py` clean.

## Summary

ENG-039, "Bind a stale-body file to its PR head and count it in the drive loop's change check",
component commands, Milestone none, Risk high, ~55 LOC, no dependencies. Retyped from Chore to Bug
because both source backlog items are defects (review 1). Priority went from low to high because the
template defines Bug priority as severity, and "an edge path is broken" counts as high. Context now
says why the gates missed the defect. Scope's opening sentence used to claim no owner-visible change.
It now lists the owner-visible changes. Criterion 1 (respec 2) is the regression criterion: the
create-only and delete-only cases in `tests/acceptance/test_drive_loop.py` fail at the base (the pass
is logged `changed=no`; implementer mutation 1) and pass with the fix. Scope is otherwise unchanged.

## Review non-blocking note 1 (folded)

Folded in as one line. The Scope sweep bullet now says every Batch gate entry is a check point, also
when no stale-body file is present. Criterion 7 (respec 2) covers that case. On the branch, manage.md
Stale PR body says "each time you enter the Batch gate, before step 1, for every such file present",
which can be read as making a Batch gate entry with no file no check point. Fixing it takes a small
prose rewording on the branch.

## Branch work that stands (tip d10ead4)

- Criteria 1-6 and 8-12: met as written, per review 1.
- Criterion 7: met through Auto-merge's sweep. The only new work is the manage.md rewording above.
- The acceptance cases still need the acceptance-test gate, which a Chore skipped.

## Diagrams

The existing control-loop flowchart (read/act/record). Unchanged.

## Open questions

none

## Overlap

None found.
