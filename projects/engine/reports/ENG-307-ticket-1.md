# ENG-307 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-307-drive-loop-model.md

Summary: "Add the total state-machine model and model test for drive-loop.sh". Chore, M7, scripts, risk standard, test-only (0 business-logic lines). It adds `tests/acceptance/models/drive-loop.json` (kind `loop`, exits 0/1/2, origin commit set at implementation time), `test_drive_loop_model.py`, and a shared stub helper module. The helper holds the claude and pass-driver stubs moved out of `test_drive_loop.py`, whose assertions stay. A fake `gh` fails the test when called. Each transition runs the loop from a per-test copy of the resolved impl's scripts. Coverage rules cover:
- argument and cap errors;
- lock contention;
- pass endings;
- yield, with full and lean requests;
- the `plugin-updated` end from ENG-266 (each literal-path file; lock and guards through the resolver);
- discovery;
- pass driver exits;
- rerun.

Patterns use `{script}`, and predicates accept both `.sh` and `.py` names for callees. Builder-held processes get group-kill teardown.

Depends on: ENG-264, ENG-266, ENG-267. ENG-267 is added because it edits `drive-loop.sh`'s stop line and `test_drive_loop.py`'s ProxyRefusedTest, and this ticket moves stubs out of that test file.

Diagrams: none (the ticket is a test of a control loop, not a change to it).

Open questions: 0.

Lint: ticket-lint with --graph and --spec passes with no errors. One warning stands: sibling-overlap with ENG-282, which is only the string `origin/main` in both Scopes. The tickets touch different scripts and test files, so they can run in parallel.

Notes for the caller:
- The plan said the loop model uses the fake `gh` and `systemctl`. The drive-loop shell itself calls neither. The ticket requires a fake `gh` that fails when called and a `systemctl` fake only if a transition needs one.
- ENG-264 defers the loop-kind harness helpers to the first loop model ticket, and this is that ticket, so the stub extraction is in Scope. The ticket also assumes ModelCase's path override can be set per test; the ticket allows the smallest change to `modelcheck.py` otherwise. That is listed under Unverified assumptions.
- The plugin copy is needed because a state that deletes a callee must never touch the live tree or the cached `old_scripts` directory.
- No scratch checkout was made, and the ticket-author self-check for `low` risk does not apply (standard).

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-307-drive-loop-model.md
risk: standard
questions: 0
