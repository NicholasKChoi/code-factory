# ENG-006 ticket report 5 (re-spec 4)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-006-rewrite-checkout-statements.md

## Summary

ENG-006 "Rewrite every checkout statement in the prompts and docs for clone-based checkouts" (Chore, agents, M1, risk high, ~155 changed prompt lines across ~20 files plus one acceptance test; depends on ENG-003, ENG-004, ENG-005, all integrated). Re-spec 4 folds in spec-gate-3's one gap: discovery's second launcher (`commands/init.md` step 5 "First discovery", via `pipelines/discovery.md` "First runs") runs before any project exists and has no `PROJECT_DIR` (checked at origin/main f3db81b). `PROJECT_DIR` is now optional for discovery. When a launch gives none, the lint-drift scanner makes no `checkout.sh` call, skips the check, and the report says why. The Q9 decision still holds: the manager's Mode `discover` step 1 always passes its `PROJECT_DIR`.

## Changes

- Scope item 3: `commands/init.md` step 5 says its scanner launches pass no `PROJECT_DIR`, so the lint-drift check is skipped (respec 4).
- Scope item 12: covers the optional input, the skip behavior and how the report explains it, the init step 5 and First runs paragraph as the places that state no `PROJECT_DIR` is passed, and a manage.md names-table note that a first run makes no `discovery-lint` scratch.
- Discovery criterion reworded (respec 4). It now includes "every launch that reaches a `checkout.sh` call passes `PROJECT_DIR`; a launch without one skips the call".
- The init/guide criterion now also covers the init step 5 statement (respec 4).
- LOC header changed from ~150 to ~155. The file list was unchanged because init.md was already in it.
- Re-spec 4 entry appended. Lint passes with no errors.

## Diagrams

The existing component flowchart and checkout-lifecycle state diagram are unchanged.

## Open questions

None. Spec-gate marked this `owner` only if the owner wants init's baseline to keep the lint check. That would need a script change, which is out of scope, and the accepted default needs no answer.

## Overlap

None found with other tickets.
