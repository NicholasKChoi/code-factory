# ENG-059 ticket report 4 (Re-spec 3)

File: tickets/ENG-059-bot-start-drive-at-boot.md

Changes: Type Chore -> Feature. The pre-existing-tests criterion no longer cites "Chore" and is tagged (respec 3). Re-spec 3 appended. Scope and the other criteria are unchanged. Branch work (tip 6077767) stands.

Lint: FAILS with one error: `milestone: a Feature names its milestone; bugs and chores are standalone tickets`. The ticket has Milestone `none`, and the template says a Feature is never standalone. I did not invent a milestone. The owner or manager must choose one of: (a) assign a milestone and a TASK-GRAPH.md row, (b) treat it as a Bug (owner-visible behavior change filed from GitHub issue #99), or (c) accept the lint exception. Open question for the owner: which milestone, if any.
