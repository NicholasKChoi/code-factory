# ENG-082 ticket report 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-082-graph-rework-guard.md
Lint: ticket-lint.py clean.

Summary: Chore, component scripts, Milestone none, Priority medium, Risk standard, about 40 LOC, no dependencies, On merge none.
`scripts/graph.sh set <id> status=rework` is refused unless the ticket named by the row's `ticket` column ends with a `## Rework N` section that has an unticked `- [ ]` item, or with a `## Re-spec N` section (the re-spec route sets `rework` with no new Rework section). Empty ticket cell, missing file, and no history section are refused too. Scope also covers the graph.sh usage header, manage.md "Rework in place" wording, acceptance cases in tests/acceptance/test_graph.py, and a CHANGELOG entry. No migration.

Judgment call: "new" section has no stored counter to compare against (reworkCount skips text-only and rebase reworks), so the guard uses the unticked-box state, which the implementer clears on each pass.

Diagrams: none (one-line "no diagram required").
Open questions: none.
Overlap: none with ENG-083 (ticket-lint.py, out of scope here). No scratch checkout made. The discovery report is at `.claude/code-factory/discovery/standalone-2026-11-17-3.md`, not under `reports/discovery/`; Source cites that path.
