# ENG-075 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-075-upgrade-warn-missing-script-allow-rules.md (lint clean)

Summary: Chore, component commands, standalone, about 12 lines, no dependencies, Risk low. Extends the Permissions check in commands/upgrade.md section 1 to look up allow entries for next.sh, fold-knowledge.sh, discovery.sh, question-bot.sh start, and push.sh with the same lookup as checks-evidence.sh. Missing rules are named and one allow.sh command is printed (plain for base rules, --with-prs when push.sh is missing, merged with --with-merge as today). The new lookups do not depend on autoMerge.maxMergeRisk.

Deviation from the backlog item: it said "one file plus a test". The check is agent-followed prose with no runnable code, so I used the prose-only form. The criteria name input scenarios, and the implementer's report must quote the base and changed prose. No test is written. A test over upgrade.md wording would not be able to fail for a real reason.

Diagrams: none (no diagram required).
Open questions: none.
Overlap: none with open tickets. ENG-073 (rules added) is already on origin/main, so there is no dependency.
Scratch checkout: none made.
