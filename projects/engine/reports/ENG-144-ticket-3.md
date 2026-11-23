# ENG-144 ticket report 3 (re-spec 1)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-144-fold-mechanical-spec-gaps-in-one-pass.md

ENG-144 "Close small mechanical spec gaps in one pass" (Chore, prompts, standard, ~45 prose LOC, no dependencies). I folded in the three `mechanical` gaps from `reports/ENG-144-spec-gate-2.md`:

1. **Which risks it covers**: the pre-lint search-and-list step in `agents/ticket.md` Lint now applies to every risk, `low` included. For a `low` ticket it is how items 2, 11 and 17 of the existing self-check are met, and the self-check text stays as it is. I removed the "standard or high" wording, and criterion 1 now says "`low` included" (respec 1).
2. **Missing `agents/ticket.md` site**: Scope now edits Re-spec mode step 2. For a gap marked `mechanical`, the ticket agent applies the gap's stated fix plus the pattern search and skips step 2's re-exploration. Every other finding is handled as today. A new criterion (respec 1) covers this.
3. **One sonnet condition**: the Risk and model choice `ticket` row in `commands/manage.md` now defines the rule once. A re-spec runs on sonnet when every finding in the launch is one of these:
   - a decided owner answer
   - a design change
   - a tech-lead test case
   - a `mechanical` gap

   Anything else makes it opus. This replaces the row's "a gate's own wording fixes" clause. Owner answers (the bullet that passes Gaps, today "on `opus`") and Re-spec route now defer to that row instead of naming their own model. The manage.md criterion is rewritten to match (respec 1).

I also took the gate's optional note: gaps are now "unmarked or marked `owner`", since spec-gate has no `designer` mark.

I added a `## Re-spec 1 - 2026-11-22` section. There is no branch, so no existing work is affected.

- Diagrams: none (prompt wording in one component; the "no diagram required" line is kept).
- Open questions: none.
- Overlap: none with ENG-143, which edits manage.md Rebases and Rework in place. This ticket edits Owner answers, Re-spec route, and Risk and model choice.
- Lint: the ticket is `standard`, so spec-gate runs on it and the self-check was skipped. `ticket-lint.py --graph ... --spec /home/choin/git/code-factory origin/main` exited 0 with no errors or warnings.
- Quoted base text checked at origin/main: "gate's own wording fixes" (manage.md Risk and model choice row) and "Re-explore the code the findings point at" (agents/ticket.md Re-spec step 2) both exist.
