# ENG-035 ticket (re-spec 1)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-035-close-issue-discarded-sibling.md

Summary: "Skip discarded and superseded tickets when choosing which PR closes an issue" (Bug, agents, standalone, low priority, standard risk, ~15 lines of prompt text in agents/tech-lead.md "PR body" Issue line plus a CHANGELOG line, no dependencies). Folded in both gaps from ENG-035-spec-gate-1.md using the gate's proposed fixes:

- Gap 1: a ticket naming the issue with no row in TASK-GRAPH.md or the ARCHIVE.md beside it counts as live and stays in the set. Status lookup is the graph row (`graph.sh get`), else a direct read of ARCHIVE.md (`get` does not read it). New criterion (respec 1).
- Gap 2: transitive rule stated explicitly: a dropped ticket is treated like a ticket that names no issue: no line, never a `Fixes` candidate, its own dependence does not block the shipping ticket's `Fixes`, but a chain from a live ticket still runs through it (consistent with the existing "follow a chain through a ticket that names no issue" rule). Case A <- D(dropped) <- B(live): A gets `Refs`. New criterion (respec 1). I chose keep-the-chain over break-the-chain because breaking it would give A `Fixes` and close the issue while live B still names it.
- Notes: criterion 1 now states behavior (dropped tickets left out, where status is read) instead of quoting "every status". The "PR description lists the greps" criterion became a repo-outcome search criterion over `agents/ commands/ pipelines/ references/`.

Criterion check: the old phrase "whatever its status" wraps across lines 140-141 of agents/tech-lead.md, so a literal `git grep "whatever its status"` at origin/main finds nothing. The criterion therefore searches the single word `whatever`; at origin/main it matches agents/tech-lead.md:140 (the Issue line, to be replaced) plus agents/ticket.md:87 and commands/manage.md:493, which are unrelated to issue counting, and the criterion scopes to statements about which tickets count toward an issue.

Diagrams: none ("no diagram required").
Open questions: none.
Overlap: none found.
Lint: ticket-lint.py prints no errors.
No scratch checkout used.
