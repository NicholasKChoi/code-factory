# ENG-072 ticket 3 (re-spec 2)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-072-needs-spec-routing-latest-reports.md

## Summary

ENG-072, "Decide a needs_spec row's route from its latest reports, and keep pending gate gaps in an owner-answer re-spec". Bug, component scripts, Milestone none, Risk high, about 70 business-logic lines (up from 60). Depends on ENG-073. I folded in the four spec-gate-2 gaps and the manager's five decisions:

1. Exit codes match what `next.sh` does at origin/main (I ran it). A missing `<PROJECT_DIR>` argument still exits 1. A non-directory still exits 2. New: an unknown subcommand, or `report`/`gaps` missing an argument, exits 2. Scope adds the header's exit line, which is wrong today. Criterion 5 drops the missing-PROJECT_DIR exit-2 test.
2. `Depends on: ENG-073`. Context names the rule group: ENG-073's base group (no flag), `next.sh` with any arguments. That rule covers the pick, `report`, and `gaps`.
3. Caller failure rules are in Context. For `report`, a non-zero exit or empty output means no launch: the manager logs an `issue:` and picks no `n` by hand. For `gaps`, a non-zero exit means the gap list is unknown: the manager logs an `issue:` and runs no re-spec. Exit 0 with empty output means no unfolded gaps. Criterion 6 adds prose scenarios for both.
4. Scope now includes the research path and the simplify brief's report path in manage.md. Both take their path from `next.sh ... report`.
5. Two notes are added. The manager calls `report` right before each launch. Only `<id>-<kind>-<n>.md` names with an all-digit `n` count, so `<id>-rca.md` and `drive-<time>.md` never do. Tests cover the name rule, and criterion 3 includes the `-rca.md` case.

The changed criteria (3, 5, 6) are tagged `(respec 2)`. I appended `## Re-spec 2 - 2026-11-16`. ticket-lint passes with no errors.

## Diagrams

Unchanged: a flowchart across components (manager, next.sh, reports dir) and a state diagram for the needs_spec pick.

## Open questions

none

## Overlap

None new. ENG-073 is now a declared dependency, not an overlap. It is in needs_review on branch eng-073-allow-rules-prompt-called-scripts. ENG-074 does not touch these lines.

## Scratch

I made no scratch checkout. I ran `next.sh` from a temp copy of origin/main.
