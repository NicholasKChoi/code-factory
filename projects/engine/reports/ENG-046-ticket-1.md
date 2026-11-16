# ENG-046 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-046-replay-guard-message-when-origin-did-not-move.md (branch eng-046-replay-guard-message-when-origin-did-not-move)

Summary: Chore, component scripts, Risk standard (Invariants "Rules agree across agents" is adjacent through the manage.md edits), ~15 LOC, no dependencies, On merge none. Source is BACKLOG line 16. `scripts/checkout.sh` `guard_replay` stops with the origin-moved wording when simplify's rebase rewrote a stacked upper branch and origin did not move (`prev` equals `origin/<branch>`). The ticket makes it say origin did not move and the branch was rewritten locally. Exit 4 and nothing moved stay as they are. manage.md Batch gate steps 1, 2 and 4, other agent or pipeline statements of the guard's reason, and the CHANGELOG are in Scope. Criteria cover the new case, the unchanged origin-moved and empty-`prev` cases, a both-moved-and-rewritten case, and tests keeping their assertions.

The root cause was traced by reading the code at origin/main (4e8a59d), not reproduced. No scratch checkout was made.

Diagrams: none (single-component line).

Open question (owner): the re-check stops every simplify-rewritten stacked update task, since a rewritten branch never descends from its unmoved origin tip. The ticket fixes the message only. Should step 4 treat that as no move? This is a separate design decision.

Overlap: none with open tickets. Lint passes.
