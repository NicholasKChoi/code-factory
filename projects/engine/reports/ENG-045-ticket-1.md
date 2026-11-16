# ENG-045 ticket report 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-045-agent-task-sync-own-commit-check.md
Branch to use: eng-045-agent-task-sync-own-commit-check

Summary: Chore, component agents, Milestone none, Priority medium (backlog said standard; the Priority field takes blocker|high|medium|low), Risk standard, about 40 lines of prompt text, no dependencies. Agents that run `checkout.sh task` on an existing checkout (implementer, docs; both "first pass and rework alike") get the same pre-call record and own-commit check the manager uses in Batch gate step 1, ending `blocked` on a changed own-commit list. The definition moves to one place, references/common.md Checkouts, and manage.md points to it. acceptance-test only recreates a missing checkout (nothing to replay) and the debugger makes a new branch, so they are left alone unless reading shows otherwise. checkout.sh is not changed.

Diagrams: none required. Open questions: none. Lint: ticket-lint.py printed no errors.

Overlap: BACKLOG.md item "a replay inside an agent's own checkout.sh task call ... skips the manager's own-commit patch-id check" is the same problem; the ticket's Source names it, so the manager can close both when this merges. No open ticket overlaps.

Note: the backlog line names "acceptance-test calls" as affected; the code shows acceptance-test calls `checkout.sh task` only when the checkout is missing, so the ticket tells the implementer to confirm that.
