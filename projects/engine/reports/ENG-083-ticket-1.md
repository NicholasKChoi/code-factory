# ENG-083 ticket report 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-083-ticket-lint-invariants-none.md

Summary: Chore, component scripts, Risk standard, about 60 LOC, no dependencies, Milestone none. `scripts/ticket-lint.py` gets an `invariants` error when `Invariants` is exactly `none` and a backticked Scope path (excluding text after `**Out of scope:**`) matches a `Paths:` glob of an INVARIANTS.md entry. INVARIANTS.md comes from `--invariants <file>`, or from the state dir inferred from the ticket path, and the check is skipped when neither exists. This leaves the template and the existing `bot/tests/test_ticket_lint.py` cases unaffected. Scope also covers `agents/ticket.md` Lint, the CHANGELOG Unreleased entry, and new acceptance cases in `tests/acceptance/test_ticket_lint_invariants.py`.

Criteria cover: match and pass-when-listed; glob semantics (`**` crosses `/`, `*` does not); no-match, entry without `Paths:`, and out-of-scope path each pass; the HTML-comment example ignored; the file-source fallbacks; `file:symbol` matching; docs; existing tests unchanged.

Diagrams: none (single component).
Open questions: none.
Overlap: none with ENG-082 (graph.sh).
Notes:
- The discovery report named in the item (reports/discovery/standalone-2026-11-17-3.md) does not exist under the project dir. I took the issue's content from the BACKLOG.md line.
- No migration is needed because no REPO.md field or state format changes.
- I ran no scratch checkout and no mutation check; the criteria name no command to run against current code. `ticket-lint.py` passes on the ticket.
