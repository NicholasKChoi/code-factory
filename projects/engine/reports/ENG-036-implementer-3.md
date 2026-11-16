# ENG-036 implementer 3 (Rework 2, text)

- Branch: eng-036-checkout-task-replay-local-commits, tip 2a035a78a084436ea73c712c38e0c2685e539ead
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-036-checkout-task-replay-local-commits
- Touched: commands/manage.md (step 4 "Record origin's tip": the sentence from "Tech-lead pushes" through "last fetched." replaced with the ticket's exact text, re-wrapped across lines).
- agents/tech-lead.md: grep for the old reason found no repeat; unchanged.
- Doc claim added: "the replay guard (step 1) measures local-only commits against the origin tip the checkout last fetched, and with the pushed head there it replays only commits made after the push." Matches Scope text (rework 2); no code changed.
- Tests/codegen/build/lint: not run; text-only change, no code touched.
- Status: needs_review
