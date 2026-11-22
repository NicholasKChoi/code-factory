# ENG-130 implementer 7 (Rework 1)

- Ticket: ENG-130, branch eng-130-board-questions-link-code-permalinks, tip fecb52ef115bed8923f3c1b6b27b2060b3c929e0 (prior tip b079db7), checkout $FACTORY_DIR/worktrees/eng-130-board-questions-link-code-permalinks. Not pushed.
- Files touched: `agents/research.md` line 57: `fetch origin,` replaced with ``run `git fetch --no-auto-maintenance origin`,``; rest of the sentence unchanged. Ticket Required-fixes box ticked.
- Doc claims: the sentence now tells the agent to run `git fetch --no-auto-maintenance origin`, matching the flag the other factory fetches pass.
- Tests, mutation checks, codegen, build, lint: not run; one-line prompt-text change, no code or tests.
- Invariant check: no other lines changed (`git diff --stat HEAD~1`: 1 insertion, 1 deletion).
- Out-of-scope findings: none.
- Status: needs_review
