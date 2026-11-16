# ENG-062 ticket report 1

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-062-load-state-version-denied.md
Lint: `ticket-lint.py` printed nothing, exit 0.

Summary: Bug, component commands, risk standard (adjacent invariants Rules agree across agents and State
upgrades are never skipped), about 10 lines of prose in commands/manage.md Load state. Root cause:
Load state's first `state-version.sh` call has handling only for exit 1; a denied call or exit 2 has no
rule, while the plan call, the post-run re-run, and the Fallback already cover denial. Fix: fail closed
like a `required` migration left, no mode work, no lock release (not yet held), a handoff item naming
plain allow.sh and `blocked` under headless drive, and a status-mode report. Criteria are prose-only
style (input scenario plus base/changed prose quotes in the implementer report).

Dependencies: ENG-051 and ENG-061 are both `integrated` in TASK-GRAPH, and origin/main manage.md already
has the ENG-051 text, so Depends on is none.

Diagrams: none. Open questions: none. Overlap with open tickets: none found.
Scratch checkout: none made.
