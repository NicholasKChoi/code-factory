# ENG-165 ticket report 5 (re-spec 1)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-165-chore-type-mismatch.md

Verdict: WRITTEN (re-spec). Risk standard (unchanged; matches the graph row). ticket-lint (--graph, --spec origin/main e385c63) printed nothing.

## Summary

"Catch a Chore whose Scope changes owner-visible behavior before implementation". Component agents, Milestone none, about 30 prose lines, no dependencies. Review-4 found the cause: the ticket made the author report a mismatch and write no ticket, but no manager path handles that report, and a re-spec had no leave to change Type, so a Type gap looped. The fix removes the need for a new manager route. Every later step reads Type from the ticket file (`run-pass.py` `ticket_type`, `pr.sh`; the graph row has no Type column), so the author now fixes the Type itself:
- standalone fix: Bug;
- milestone ticket: Feature, same Milestone;
- standalone Chore that adds new behavior: there is no standalone Type for it, since ticket-lint requires a Feature to name a milestone. On a new launch it is reported as "needs a design decision", which `pipelines/standalone.md`'s existing path already handles. On a re-spec it becomes an Open question marked `owner`, with choices a re-spec can carry out.

Spec-gate item 13 (now named explicitly, per spec-gate-2's note) follows the same pairing and marks only the standalone new-behavior case `owner`. The Bug checks in `pipelines/standalone.md` `## ticket` and `commands/manage.md` Re-spec route are clarified to read the ticket file's Type, so a Chore retyped to Bug still gets its Proposed docs item filed. The criteria are prose-only scenarios (three new-launch cases, one re-spec case), plus:
- the spec-gate clause, and the agreement of its list with ticket.md and review.md;
- the manager's Bug check;
- the base and changed prose quoted in the implementer's report;
- prose only plus lint;
- CHANGELOG;
- invariants.

Review-4's non-blocking notes are folded in: the line wrap, and spec-gate's list leaving out owner-visible script output.

## Diagrams

One Mermaid flowchart (crosses components: manager, ticket agent, spec-gate, review, ticket file).

## Open questions

none

## Overlap

- ENG-150 (needs_review, high) rewrites `pipelines/standalone.md` `## ticket`'s "over ~400 lines or needing a design" paragraph and the Sibling paths bullet to read the ticket agent's `NEEDS_DESIGN`. This ticket keeps out of both: the new-behavior case reaches them as "needing a design", which ENG-150's `NEEDS_DESIGN` already covers. It edits only the separate Bug/Proposed-docs paragraph of that section, and a different sentence of manage.md's Re-spec route than ENG-150 touches. So no Depends on is set. Expect a small textual rebase if ENG-150 merges first.
- ENG-163 edits a different bullet of `agents/ticket.md` Write and spec-gate item 2. No overlap.

## Branch work

On `eng-165-chore-type-mismatch` (tip 8643019), the item 13 placement and the locations of the edits still stand. The ticket.md sentence, the spec-gate clause, and the CHANGELOG text are rewritten to the new end state.

## Out-of-scope finding

`scripts/run-pass.py` `on_ticket` does not file a re-spec report's `## Proposed docs item`, which `commands/manage.md` Re-spec route requires for a Bug. It is not wired into manage.md yet, so this is for whichever ticket wires it in.
