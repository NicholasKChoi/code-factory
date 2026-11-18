# ENG-090 implementer-5 (rework 1)

- Branch eng-090-designer-trace-caller-arguments, tip 28be8bc3fd8a384226fd8849468bcfb01fcc66ec (parent 230563b).
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-090-designer-trace-caller-arguments
- Files: `agents/designer.md` (lines 49-52: replaced the folder-list sentence with the required text, rewrapped over lines); ticket Rework 1 box ticked.
- Doc claim: "Find callers by reading the code, not from memory of how the contract is usually called: grep the name across the repo, including every launch site (a command, agent, pipeline, or script that invokes it), and include first-run and error paths that run before state exists." Text is the ticket's verbatim.
- Lint (commands.lint): rc 0 (shellcheck skipped if absent). No tests apply (prose only); no unit run beyond lint requested. Mutation checks: none, no tests written.
- Own-commit check: checkout.sh not re-run (existing checkout, no sync).
- Status: needs_review
