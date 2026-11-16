# ENG-035 spec gate 1

Verdict: NEEDS_SPEC (two small gaps, both fixable by the ticket agent without the owner)

Checked at origin/main: agents/tech-lead.md Issue line (lines 137-148) matches the ticket's quoted
"whatever its status" wording; graph.sh `archive` exists and writes ARCHIVE.md beside the graph; `get` reads
only the graph file (so the ARCHIVE lookup is a direct read); `discarded` and `superseded` are real
statuses (manage.md 652). Grep of agents/, commands/, pipelines/, references/ finds no other statement of
the "every ticket whatever its status" rule (agents/ticket.md 53-55 only defines the Source form).
CHANGELOG already has the Fixes/Refs entry, so a new line under Unreleased is natural. Risk standard,
Invariants, On merge, Unverified assumptions, diagrams, size: fine.

## Gaps

1. Scope, status lookup - a ticket file in the set with no row in TASK-GRAPH.md and none in ARCHIVE.md
   (filed, not yet added to the graph) has no status; the ticket says only that "every other status"
   stays. An implementer guesses whether it counts. Fix: state that a ticket with no row in either file
   counts as live (stays in the set), and add that to the acceptance criteria.
2. Scope, transitive chain - "the dropped ticket is not a dependent whose Depends on edges are
   followed" is ambiguous for A <- D(discarded) <- B(live, same issue). Today B depends on A
   transitively through D, so A gets Refs. Does the new rule break the chain at D (A gets Fixes while live
   B also Fixes or ties on id) or keep it? Fix: state the rule explicitly, e.g. "a dropped ticket is
   removed from the graph before dependencies are followed, so a chain that runs through it is broken",
   or the opposite, and add a criterion with that case.

## Notes

- Criterion 4 asks that the PR description list the greps run; that is process evidence, not an
  observable repo outcome. Consider "a grep of agents/, commands/, pipelines/, references/ for the old
  wording finds nothing outside tech-lead.md's replaced text" instead (doc-wording search is allowed).
- Criterion 1 quotes "every status"; phrase as behavior ("the scan no longer includes discarded or
  superseded tickets") to avoid pinning wording.
