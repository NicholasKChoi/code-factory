# ENG-056 ticket 4 (re-spec 3)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-056-auto-merge-match-head-commit.md
Lint: `ticket-lint.py` clean.

## Gap resolved (spec gate 3, gap 1)

ENG-054 compares decline reasons by cause class, and its class list has no class for a merge that ran and failed. ENG-056 gave a failed merge no class and compared by "same reason".

## Changes

- Context, ENG-054 bullet: now states ENG-054's reason classes (class named first, then detail; one class per unmet condition or checks-evidence outcome; first failing condition in list order decides; no failed-merge class) and its class-only repeat rule.
- Scope, logging bullet (respec 3): ENG-056 extends ENG-054's class list with one class for a failed `gh pr merge` (implementer picks the label), placed last in list order because the merge runs only after every condition holds. The list's lead-in is adjusted so it also covers this class. `<reason>` = that class first, then as detail the stderr first line and the head-moved wording. Repeats compare by class, so a different stderr line or moved head alone logs no new line.
- Out of scope: ENG-054's existing reason classes are added to the list.
- Criterion 5 (respec 3): the class exists and is last in the list, and no sentence still limits classes to unmet conditions. The reason leads with the class. Scenarios: a repeat failed merge with a different stderr line or head logs no new line (same class); a failed merge after a decline of another class logs a new line.
- Appended `## Re-spec 3 - 2026-11-16`.

ENG-054's ticket was not edited.

## Diagrams

None (single component, outside the core control loop).

## Open questions

none

## Overlap

ENG-054 holds the class list that this ticket extends. ENG-056 depends on ENG-054, so it only adds to the list. If the manager would rather have ENG-054 carry the class, it moves there and this Scope bullet shrinks to the detail content.
