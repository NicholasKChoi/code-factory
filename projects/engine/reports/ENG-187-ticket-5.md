# ENG-187 ticket report 5 (re-spec 2)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-187-deny-background-agent-launches-in-drive-pass.md

Summary: ENG-187 "Deny background agent launches in a drive pass with a PreToolUse hook" (Bug, component scripts, standalone, about 70 LOC, Depends on ENG-186). Re-spec folds in the one spec-gate-4 gap: the driver-args test (`test_driver_env_and_claude_args` in `tests/acceptance/test_drive_loop.py`) was declared unchanged, but its `assertEqual(args, argv)` session comparison breaks once only the session's `--settings` carries hooks. Scope now says: the expected driver args (`want`) stay unchanged; ENG-186 (its respec 2) owns the session-comparison edit and this ticket inherits it; after this ticket the comparison must remove every hook registration (cap hook and this one) from the session's `--settings`, and this ticket extends ENG-186's edit only if that edit removes just the cap-hook command. A new (respec 2) criterion covers the driver args carrying neither hook and the session comparison; the existing-tests criterion is reworded so "unchanged" covers only the driver's expected value. Other criteria (deny on true/absent, type-independence, fail open, both hooks in `run_claude` `--settings`, docs) unchanged. Searched the tests for `--settings` pins: only `SessionLaunchTest.test_session_flags_and_env` (already in Scope) and the driver-args test pin it.

Diagrams: the existing component flowchart, unchanged.

Open questions: none.

Overlap: none new. ENG-186's ticket already names the driver-args edit as its own (respec 2), so the two tickets now agree on who makes it.

Lint: `ticket-lint.py --graph --spec /home/choin/git/code-factory origin/main` printed no errors or warnings. Risk is standard, so spec-gate runs the checklist (no self-check list).

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-187-deny-background-agent-launches-in-drive-pass.md
risk: standard
questions: 0
