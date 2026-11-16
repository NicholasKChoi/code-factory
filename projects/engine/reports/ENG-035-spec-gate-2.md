# ENG-035 spec gate 2

Verdict: READY

Both gaps from gate 1 are closed.

- No-row ticket: Scope and a criterion now say a ticket with no row in TASK-GRAPH.md or ARCHIVE.md is live and stays in the set.
- Transitive rule: stated explicitly (a dropped ticket is treated like a ticket naming no issue, so a chain through it still runs). The A <- D(discarded) <- B(live) case has its own criterion, and the discarded-dependent case (A gets Fixes) is consistent with it.

Checked at origin/main:
- `agents/tech-lead.md` lines 137-148 match the quoted "whatever its status" wording. The word `whatever` is split across a line wrap, so searching the single word is right.
- Other hits for `whatever` in `agents/ticket.md:87` and `commands/manage.md:493` are unrelated to issue-closing. The criterion is scoped to "a statement about which tickets count toward an issue", so it holds.
- No other statement of the rule exists in agents/, commands/, pipelines/, references/.
- `graph.sh` has `get` and `archive`. `archive` writes ARCHIVE.md beside the graph and only moves integrated, superseded or discarded rows. The direct ARCHIVE read the ticket names is correct.
- Risk, Invariants, On merge, Unverified assumptions, diagrams, size and no-tests-depend-on-it all hold. This is prompt text only.

Notes (non-blocking):
- The ARCHIVE.md row format matches the graph's table, so "read the status column" is enough for the implementer.
