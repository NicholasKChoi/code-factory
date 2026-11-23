# ENG-150 ticket report 1

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-150-gate-agents-write-verdict-block.md

## Summary

"Gate agents end their reports with a verdict block, Required fixes, and Spec gaps". Feature, M4,
component agents, Risk high (changes the cross-component report contract the manager reads; adjacent
to "Rules agree across agents"), about 120 lines of prose over `references/common.md`, eight agent
files (spec-gate, ticket, implementer, docs, review, acceptance-test, suite, tech-lead),
`commands/manage.md`, `pipelines/standalone.md`, and `CHANGELOG.md`. Depends on none (plan dependsOn
column). Covers M4.2 (verdict block and sections). Criteria: the block rules once in common.md; each
agent's word set and keys per design/M4.md; scenario criteria for a text-only review, a mixed
acceptance-test (any spec-gap makes SPEC_GAP), a mixed suite FAIL (per-task `### <id>` groups), a
tech-lead non-fast-forward stop (NEEDS_HUMAN_REVIEW plus `pr:` lines), and a too-big standalone
ticket (NEEDS_DESIGN); manage.md Rework in place copies Required fixes verbatim and takes changed
criteria from `criterion:` lines; renamed words (`REQUEST CHANGES`, `NEEDS HUMAN REVIEW`) and gap tags
(`[owner]`/`[mechanical]`) updated at every statement (sites listed in Scope); CHANGELOG; invariants.

Choices made where the design is silent (stated in Scope, not as questions): when each key is
written; any spec-gap failure makes acceptance-test SPEC_GAP (matches today's Re-spec route); `pr:`
lines on any tech-lead word for every PR the run pushed; `## Spec gaps` sits just above `## Verdict`
like Required fixes; `SKIPPED` is acceptance-test's existing no-harness stop; `EMPTY` is tech-lead's
empty-stack stop; `NOT_LINEAR` is its stack-check stop.

On merge: a CONTEXT.md Key surfaces line update (the verdict-words line names `REQUEST CHANGES`).

## Diagrams

One Mermaid flowchart (crosses components: agents -> report -> manager -> ticket Rework, with the
later `verdict.py` reader dotted). No state diagram: gate transitions are unchanged.

## Open questions

none

## Spec-gate risk to note

Item 16 (untested hotspots, high risk): the plan says "No wording test (CLAUDE.md); B's tests pin
the grammar on fixtures", and A has no dependency on B, so the manager-side routing stays prose. The
ticket states this in an explicit criterion (the one machine decision, accept/reject and word sets,
lives in `scripts/verdict.py` with its tests in ENG-151) and requires the implementer to list every
changed statement for review's "Rules agree" search. Spec-gate may still flag it; the alternative
would be making ENG-150 depend on ENG-151 and having manage.md route through `verdict.py`, which
departs from the plan's dependsOn.

## Overlap

None with open tickets (only live row ENG-149, bot). Sibling boundaries: ENG-151 parser, ENG-152
driver-written Rework, ENG-155 manage.md Driver handoff / driver-written Rework note and
`docs/guide.md` are explicitly out of scope. ENG-155 also edits manage.md Rework in place; it depends
(via E) on this ticket, so it sees this end state.

## Lint

`ticket-lint.py --graph TASK-GRAPH.md --spec /home/choin/git/code-factory origin/main <ticket>`:
clean (first run flagged a backticked `bot/tests/` path pulling in "No owner answer is lost"; the
path was reworded). The form without `--graph` is also clean. Spec-gate self-check skipped (high
ticket; spec-gate runs it). Searches for items 2, 11, 17 were run over agents/, commands/,
pipelines/, references/, docs/, README.md, scripts/, tests/, bot/; sites are listed in Scope 3-6, 8.
No scratch checkout was made.
