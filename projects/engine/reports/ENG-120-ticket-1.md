# ENG-120 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-120-lessons-shared-state-not-tmpdir.md

Summary: Chore, component scripts, milestone none, risk low, 0 LOC, no dependencies. Scope appends the exact retro-2026-11-21 pattern 7 entry to the state dir's LESSONS.md (Paths scripts/**, bot/**). On merge carries the append, because LESSONS.md lives in $FACTORY_DIR, not the code repo. Criteria: entry appended with earlier entries unchanged; no code-repo diff.

Diagrams: none (single-component line). Open questions: none. Overlap: none.

Lint: ticket-lint with --graph and --spec ran clean (no output). Spec-gate items 1-15 were not itemized; the ticket changes no code, tests, docs, or script contracts, so I treated them as n/a.

Note for manager: the ticket has no code-repo change, so the implementer has nothing to commit; applying the entry through On merge (or directly) is the intended route.
