# ENG-001 ticket report 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-001-acceptance-harness-fixture.md
Lint: ticket-lint.py printed no errors.

Summary: "Acceptance harness fixture with init-state and locate cases". Type Feature, Milestone M1, component scripts, risk standard, no dependencies, about 360 lines of test and harness code with no business logic. It builds `tests/acceptance/fixture.py` (`PLUGIN_ROOT`, `Scratch`, `ScratchCase`, isolated env, `stub_gh`, `add_row`, `legacy_worktree`). It adds `test_init_state.py` (`with_state = False`) and `test_locate.py`, plus a CHANGELOG entry and a CLAUDE.md line naming the acceptance command. Criteria cover the fixture layout, env isolation, cleanup and run semantics, `add_row` and `legacy_worktree`, each init-state and locate case from the design's coverage table, and the lint and py_compile checks.

On merge: the four state REPO.md items (`acceptanceHarness`, `commands.acceptance`, `commands.lint` py_compile append, Review checklist Scripts line). `exemplars` is left out and goes to the ticket that adds `test_lock.py`.

Diagrams: none (single-component, no diagram required).

Open questions: none.

Overlap: none. No other tickets exist yet. `legacy_worktree` is defined here but only a later ticket's tests need it, so one test in this ticket pins it.

Notes:
- Nothing was run against the harness: this ticket authors it, and it is not built yet. No criterion names a search or mutation command, so there were no commands to check.
- Scope item 5 lets CLAUDE.md name `commands.acceptance`. This is a small docs fix I added beyond the outline, not something the design lists.
- `bot/tests` baseline: 67 tests, 18 skipped.
