# ENG-259 ticket report (re-spec 1)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-259-ticket-lint-skip-fenced-headings.md

Folded in both mechanical gaps from spec-gate-2:
- Scope now names `scope_paths` alongside `section`, covering the start lookup and the end bound over non-fenced lines only.
- A `(respec 1)` criterion covers a Scope path after a fenced `## ` line, and a fenced `## Scope` before the real Scope not becoming the start, for both functions.

Context was updated to match, and `## Re-spec 1 - 2026-12-20` was appended. `ticket-lint.py --graph --spec` printed nothing (no errors or warnings).

Open questions: none.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-259-ticket-lint-skip-fenced-headings.md
risk: standard
questions: 0
