Re-spec 1 of ENG-185 (mechanical gap). Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-185-standalone-pr-base-check.md

- Scope now requires a stderr message that names the refused base and says a standalone PR bases on the base branch. The wording is left to the implementer.
- Criterion 1 asserts only that the message contains the refused base name.
- The Scope note says pr.sh parses TASK-GRAPH.md itself, as `pr_title` does, and does not call graph.sh.
- Re-spec 1 section appended.
- ticket-lint passed with no output.
- No diagrams. Open questions: 0.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-185-standalone-pr-base-check.md
risk: standard
questions: 0
