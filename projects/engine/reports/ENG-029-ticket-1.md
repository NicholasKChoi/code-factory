# ENG-029 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-029-suite-log-location.md

Summary: Chore, component agents, Milestone none, Priority low, Risk low, about 5 lines of prompt text, no dependencies. `agents/suite.md` step 4 must name the scratchpad directory as the unit log's location, with a per-batch file name. It must say the log is never under `worktreeRoot` and never inside the scratch checkout. The checkout is excluded because step 5's dirty-tree check would flag an untracked log. The ticket also covers a grep of agents, commands, pipelines and references for conflicting statements, plus a CHANGELOG entry. Lint passes.

Diagrams: none (single-component).
Open questions: none.
Overlap with existing tickets: none found. `git fetch origin` printed ref-lock errors for several remote branches, but origin/main was readable.
Scratch checkout: not needed, so none was made.
Scope note: the item's title wording ("to the scratchpad, not worktreeRoot") was read as the desired end state. The logs found in `worktrees/` are the symptom.
