# ENG-066 ticket report

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-066-repo-md-plugin-main-checkout-note.md

Docs, Milestone none, component scripts, Risk low, Priority low (standard is not a Priority value; low chosen), 0 LOC, no dependencies, On merge none. Adds one bullet to `$FACTORY_DIR/REPO.md` `## Conventions not captured in styleSources` per retro-2026-11-16 pattern 8: the plugin runs from the owner-updated main checkout; when reconcile records a merge changing plugin dirs and the code repo HEAD is not the new base tip, file one "pull main" handoff (restart the bot if `bot/` changed) and keep a single open item. Directory list checked against the repo (`hooks/`, not `hook`).

Flag: the edit is in the state dir, so the code repo diff is empty and code-repo gates may have nothing to run. The manager can apply it directly. The ticket says so.

Diagrams: none. Open questions: none. Overlap: none. Lint passed. No scratch checkout made.
