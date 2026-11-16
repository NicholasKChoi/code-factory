# ENG-035: Skip discarded and superseded tickets when choosing which PR closes an issue

- **Type**: Bug
- **Component**: agents
- **Milestone**: none
- **Priority**: low
- **Risk**: standard
- **Invariants**: Rules agree across agents (agents/**, pipelines/**)
- **Unverified assumptions**: none
- **LOC estimate**: 15 (prompt text in agents/tech-lead.md and a CHANGELOG.md line; no code)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item reported by ENG-027 (tech-lead report batch-ENG-027-ENG-027-tech-lead-1.md)

## Context

`agents/tech-lead.md` "PR body", Issue line, scans every ticket file in `$PROJECT_DIR/tickets/` naming the same `GitHub issue #<n>` "whatever its status" and gives `Fixes #<n>` only to a ticket no other ticket in that set depends on. A sibling that was discarded or superseded still sits in that set, so when it depends on the shipping ticket, the shipping PR gets only `Refs #<n>` and no PR ever carries `Fixes`: the issue never closes. A ticket file holds no status (status lives in the TASK-GRAPH.md row, or in `ARCHIVE.md` beside it once archived), so the existing text has no way to tell a dead sibling from a live one. The prompt text is read by no script or test, so nothing caught it; the tech-lead review of ENG-027 flagged it.

## Scope

- `agents/tech-lead.md`, "PR body", Issue line: the set of tickets compared leaves out every ticket whose status is `discarded` or `superseded`. Say where tech-lead reads that status: the ticket's row in `TASK-GRAPH.md` (`scripts/graph.sh <graph> get <id>`), else its row in the `ARCHIVE.md` beside the graph (`graph.sh archive` moves rows there; `get` does not read it, so this is a direct read). A ticket with a row in neither file (filed but not yet added to the graph) is live and stays in the set. Every other status (merged, in this batch, not yet built, `blocked`, `needs_spec`) stays in the set. Replace the "whatever its status" wording, which this makes untrue.
- Same Issue line, transitive rule, stated explicitly: a dropped ticket is treated like a ticket that names no issue. It carries no line and is never a candidate for `Fixes`, and its own dependence on a ticket does not stop that ticket from carrying `Fixes`; but a `Depends on` chain from a live ticket in the set still runs through it, as the existing rule already follows a chain through a ticket that names no issue. So with A shipping, D (`discarded`, same issue) depending on A, and B (live, same issue) depending on D, B still depends on A transitively and A carries `Refs #<n>`. When the shipping ticket is the only ticket left in the set, it carries `Fixes #<n>`.
- Grep `agents/`, `commands/manage.md`, `pipelines/`, `references/` for other statements of which tickets count toward an issue and make them agree. Add a line to `CHANGELOG.md` under `## Unreleased`.

**Out of scope:** closing an issue whose only remaining tickets are all discarded or superseded (no PR ships); scanning other projects' `tickets/`; changing `scripts/graph.sh` or `ticket-lint.py`; rewriting an already-merged PR body.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] (respec 1) `agents/tech-lead.md` leaves tickets whose status is `discarded` or `superseded` out of the compared set, and names where the status is read (the graph row, then the `ARCHIVE.md` row beside the graph).
- [ ] (respec 1) The text covers a ticket naming the issue with no row in the graph or `ARCHIVE.md`: it counts as live and stays in the set, so if it depends on the shipping ticket the shipping PR carries `Refs #<n>`.
- [ ] (respec 1) The text states the transitive rule for a chain through a dropped ticket: with A shipping, D (`discarded` or `superseded`, same issue) depending on A, and B (live, same issue) depending on D, A carries `Refs #<n>`; D is never given a line.
- [ ] The text covers the case that shows the bug: ticket A ships and names `GitHub issue #<n>`; ticket B names the same issue, depends on A, and is `discarded` or `superseded`; A's PR carries `Fixes #<n>`, not `Refs #<n>`.
- [ ] The text keeps the existing results for live siblings: a sibling that depends on the shipping ticket and is not `discarded` or `superseded` still leaves the shipping PR with `Refs #<n>`, and the highest-id tiebreak between tickets with no dependency still applies.
- [ ] (respec 1) A search of `agents/`, `commands/`, `pipelines/`, and `references/` for the word `whatever` (the old phrase "whatever its status" wraps across a line in `agents/tech-lead.md`, so search the single word) finds none in a statement about which tickets count toward an issue.
- [ ] No ticket-id or process wording appears in the text tech-lead writes into a PR body.
- [ ] `CHANGELOG.md` `## Unreleased` has an entry.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-15

- Underspecified: the status of a ticket with no graph or `ARCHIVE.md` row, and whether a `Depends on` chain runs through a dropped ticket.
- Changed: a ticket with no row is live; a dropped ticket is treated like one naming no issue (no line, no `Fixes`, chains still run through it); the doc-search criterion is now a repo outcome over a word that survives the line wrap; criterion 1 states behavior, not wording.
- No branch work exists yet; nothing to keep or discard.

## Rework 1 - 2026-11-15 (review, text)

Review passed criteria 2-8; criteria 1 and 9 failed only on this finding. Review passed no earlier gate; bounced tip 27aa2e9.

### Findings

- agents/tech-lead.md:142-143 (text): the new sentence calls `scripts/graph.sh <graph> get <id>` (bare path, `<graph>` unfilled), which breaks "Plugin paths stay portable" and cannot run from the code-repo checkout.

### Required fixes

- [ ] Replace that sentence verbatim with: "Read a status from the ticket's row in `$PROJECT_DIR/TASK-GRAPH.md` (`bash ${CLAUDE_PLUGIN_ROOT}/scripts/graph.sh $PROJECT_DIR/TASK-GRAPH.md get <id>`), else from its row in the `ARCHIVE.md` beside the graph (`get` does not read it; read the file directly)." (text)
- [ ] Re-wrap the paragraph to about 100 columns (line 151 is about 125). (text)
