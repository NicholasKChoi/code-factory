# ENG-133 implementer 7 (Rework 1)

- Branch eng-133-drive-loop-run-claude-cap, tip 68774bd1ea3f4c39259a227bafe23bac2d0101fe (was bac6a33), checkout $FACTORY_DIR/worktrees/eng-133-drive-loop-run-claude-cap.
- Files: commands/manage.md (Fresh-session loop sentence replaced verbatim per Rework 1, re-wrapped); docs/guide.md (drive-loop paragraph sentence replaced verbatim, re-wrapped). Both Rework 1 boxes ticked in the ticket.
- Doc claims: both now say a pass loads code-factory and Claude Code's builtin plugins; true per scripts/drive-loop.sh `summarize`, which skips `@builtin` sources.
- Lint (commands.lint): rc 0. No code, tests, or CHANGELOG touched; no tests run (text-only fix); no mutation checks apply.
- Status: needs_review.
