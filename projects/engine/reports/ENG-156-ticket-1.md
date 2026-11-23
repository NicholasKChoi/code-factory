# ENG-156 ticket report 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-156-drive-cost-agent-lines.md

Title: Attribute drive-log `agent:` lines in drive-cost.py. Component scripts, Feature, M4 (outline G), risk standard, ~50 LOC, Depends on none.

Covers: agent:-line charging to agent and ticket, the `session=driver` pass line (no session, no manager cost, no double counted logged cost, still a pass), mixed logs, non-ticket ids, missing transcript and `session=None` rules, existing tests unchanged.

Diagrams: none (single component).
Open questions: none.
Lint: ticket-lint --spec origin/main exits 0 (after listing Invariant "Merging stays gated").
Overlap: none. ENG-154 (E) writes the lines; this ticket parses the design's line form only.
Design choice for the implementer to note: an agent session's subagents keep their own type and tickets; the session itself is charged to its agent.
