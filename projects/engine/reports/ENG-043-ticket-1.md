# ENG-043 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-043-stackmarker-source.md (branch eng-043-stackmarker-source)

Chore, component agents, milestone none, priority low, risk low, ~6 LOC wording, no dependencies, On merge none. Lint passes.

Finding: `<stackMarker>` appears in agents/tech-lead.md (footer template) and agents/rebase.md (Bookkeeping step 2). The field lives in PROJECT.md (`templates/PROJECT.md`, `cf-stack`), not REPO.md. common.md's profile table does not load PROJECT.md for rebase, so the ticket also has rebase read that one field from `$PROJECT_DIR/PROJECT.md`.

Diagrams: none required. Open questions: none. Overlap with other tickets: none found. No scratch checkout made.
