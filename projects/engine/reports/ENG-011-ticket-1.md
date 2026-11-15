# ENG-011 ticket report 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-011-rework-push-owner.md (lint clean)

Summary: Bug, component commands, Milestone none, Priority medium, Risk high (changes the batch-gate control loop; adjacent to Rules-agree and Merging-stays-gated), ~45 lines of prompt prose, no dependencies, On merge none, no migration.

Cause: manage.md Batch gate skips tasks that already have a PR; tech-lead pushes only in its open-the-drafts path. A reworked in_review task therefore passes review and acceptance but its commits are never pushed (no CI on the fix, stale PR body). Tech-lead step 2 already says "update an existing PR", so it is the natural pusher.

Proposed rule: tech-lead stays the only task-branch pusher (plain fast-forward push; force-with-lease stays rebase-only). A tested task with an open PR and new commits joins the tech-lead run as an "update": push, no gh pr create, rewrite PR body and stack footer. Blockers push nothing. After the push manage restarts ci-wait on the new head and launches the rebase agent for any PRs above. Push is not create/ready/merge, so Merging-stays-gated holds. Readers to fix are listed in Scope (manage.md Batch gate steps 1, 2, 4 and the skip line, Babysit ESCALATE line, tech-lead.md, plus a grep over commands/agents/pipelines/references/docs/guide.md/README.md).

Diagram: state diagram of the rework-to-in_review path.

Open question: owner - rewrite the whole PR body on update, or append a note plus a refreshed footer.

Overlap: none with open tickets. Not over 400 lines; no design needed.
