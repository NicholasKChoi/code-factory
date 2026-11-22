# ENG-137 ticket (3): re-spec 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-137-drive-pass-babysit-ci-wait-foreground.md

## Summary

ENG-137 "In a drive pass, babysitting waits on CI in the foreground under a bound" is a Bug in `commands` (Milestone none, Risk standard, no dependencies, Source GitHub issue #179). The fix is prose only, in `commands/manage.md` plus a `CHANGELOG.md` entry, about 30 LOC. Both spec-gate-2 gaps are folded in:
1. A new `(respec 1)` Scope bullet makes every `ci-wait.sh` start in Mode `babysit` follow the drive-pass rule: foreground, bounded, and exit 124 ends babysitting of that PR for the pass. That covers:
   - the first wait (the "Wait with a background shell command" sentence and the `# run_in_background` block);
   - the restart after a PENDING, RERAN, or FIXED verdict (after FIXED, on the new recorded head);
   - the restart from the tech-lead update push after an ESCALATE with a scoped defect.
2. The first Scope bullet now names the bound, matching the open-PR pass's checks step at base: the script default of 300 s (no bound argument), with a Bash tool timeout of 6 minutes above it.

Two `(respec 1)` criteria were added:
- a RERAN/FIXED restart scenario, with the base and changed restart prose quoted in the implementer's report;
- the named bound.

Facts checked at origin/main b393358:
- `checks-evidence.sh` defaults to a 300 s bound.
- In `manage.md`, the open-PR pass says "5-minute bound (6 minutes)".
- Mode `babysit` contains the "then start `ci-wait.sh` again" and "restart babysitting from that push" phrases.

`## Re-spec 1 - 2026-11-22` was appended. There is no branch work yet (the TASK-GRAPH row has no branch).

## Diagrams

None needed: the change stays in one component and does not touch the core control loop.

## Open questions

None.

## Overlap

None found.

## Lint

`ticket-lint.py --spec` gave exit 0 with no errors or warnings. The ticket is `standard`, so spec-gate runs on it and the item-by-item self-check was skipped.
