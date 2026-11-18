# ENG-099 ticket report

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-099-auto-merge-gh-pr-ready-failure.md

Chore, component commands, ~8 lines of prose, no dependencies, Risk standard. Scope: in commands/manage.md Auto-merge, state that a non-permission `gh pr ready` failure is a `merge-failed` decline, the PR keeps its state (a draft stays a draft), no `gh pr merge` runs and no retry. Extend the Decline line `merge-failed` class bullet, and align readers that contradict it (Open-PR pass step 5, the Auto-merge paragraph saying a failed-merge PR "already ran `gh pr ready`", Batch gate step 5). Add a CHANGELOG Unreleased bullet.

Diagrams: none (prose, single component). Open questions: none. Lint: clean. Overlap: none with open tickets (ENG-096 edited Open-PR step 5 and is merged; ENG-098 branch exists but its text is already on main).
