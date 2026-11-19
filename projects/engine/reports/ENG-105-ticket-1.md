# ENG-105 ticket report 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-105-next-sh-unbulleted-backlog-items.md
Branch name: eng-105-next-sh-unbulleted-items

Summary: Bug, component scripts, Milestone none, Priority medium, Risk standard, ~10 LOC, no dependencies, On merge none. ticket-lint exit 0, no warnings.

Format check: BACKLOG.md's documented format (commands/manage.md Backlog intake: "one bullet per item"; bot/intake.py writes bullets) makes an unbulleted line not an item. The issue's literal case is therefore invalid and out of scope. The real mismatch: manage.md says a tag "elsewhere in its first line counts too", but scripts/next.sh (regex `^- \(([^)]*)\)`) matches only a leading tag, so `- [follow-up X] (standalone bug) ...` is missed. The ticket fixes that and adds tests, including that unbulleted lines and continuation-line tags do not count.

Caveats: the discovery report path ($PROJECT_DIR/discovery/standalone-2026-11-18-9.md) does not exist, so evidence comes from reading origin/main. `git fetch` printed "unable to update local ref" for code-factory-state (state branch checked out); origin/main was read fine. Matching a tag anywhere in the first line can pick up a parenthesized tag word used in prose; that follows the documented rule.

Diagrams: none. Open questions: none. Overlap: none (BACKLOG #150, #151 touch other files).
Invariant adjacent: Rules agree across agents.
Suggest closing/commenting on issue #152 that the unbulleted case is by design.
