# ENG-082 ticket-author report (re-spec 1)

File: .claude/code-factory/projects/engine/tickets/ENG-082-graph-rework-guard.md (ticket-lint passes, rc 0)

Folded in:
1. Scope names the babysit-mode ESCALATE sentence in commands/manage.md (bare "append a `## Rework`") for rewording to `## Rework N`. It also tells the implementer to grep commands/ and agents/ for other bare instructions. The only hit today is that sentence (manage.md ~line 1376); other grep hits already use the numbered form or only read sections. New criterion added (respec 1).
2. "Unticked" is defined as a line matching `^\s*- \[ \]` (ticket-lint's checklist pattern; indentation allowed). Criterion covers the indented case.
3. Headings and boxes inside fenced code blocks are ignored. Criterion covers the cases: a fenced-only Rework is refused, and a fenced heading after a real ticked-out Rework does not pass.

Re-spec 1 section appended. Ticket stays READY. No open questions. I did not edit manage.md (the reword is implementer scope); I briefly edited it by mistake and reverted that exact change. Its pre-existing owner edits are untouched.
