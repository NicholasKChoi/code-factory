# ENG-181 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-181-requirechecks-unrun-workflow.md

Summary: Bug, component scripts, Milestone none, Priority medium, Risk high (guards merge qualification; REPO.md field plus migration), about 140 LOC, no dependencies. The design call is bounded, so no NEEDS_DESIGN: a new optional `autoMerge.requiredChecks` list (default empty, current behavior unchanged). `ci-wait.sh` and `checks-evidence.sh` take repeatable `--require <name>`, verify each name is present and passing on the head after the watch, and keep polling for an absent one until the bound (exit 124). The logged-GREEN shortcut is skipped when names are given. `run-pass.py` and the manage.md call sites read and pass the list. Migration 013 adds the template line and `stateVersion` bumps. Criteria cover absent, passing, and failed required checks, whole-name matching, repeated names, the shortcut, the driver pass-through, and the migration cases.

Diagram: flowchart (REPO.md to manager to scripts to GitHub).

Open questions: none. Note: with the default empty list the bug remains for repos that never fill it; init offers to fill it from detected workflows (Scope). Making a non-empty default is an owner choice not taken here.

Overlap: none with ENG-180 (board format). Scratch checkout: none made. Lint: ticket-lint with --spec passes. Low-ticket self-check: n/a (risk high).

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-181-requirechecks-unrun-workflow.md
risk: high
questions: 0
