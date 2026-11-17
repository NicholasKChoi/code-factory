# ENG-067 implementer report 1

Ticket ENG-067, branch eng-067-standalone-ticket-stage-same-file-serial, tip d343a1e604aa4c04a4030fe2561b2b5d5b5a1bff, base 17d7a1f1276e4574a6d685f4cb191f80b0d18700 (origin/main).
Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-067-standalone-ticket-stage-same-file-serial

## Files
- pipelines/standalone.md, pipelines/docs.md: `## ticket` drops "in parallel"; identical "Launch order" block (order, same file, disjoint, no-file barrier, overlap relaunch, Depends on, exception to manage.md); graph call gains `dependsOn=<sibling id>`.
- commands/manage.md: Mode: run step 0 points to the pipeline files for launch order; the "Launch parallel agents together" paragraph names the ticket stage as the exception.
- agents/ticket.md: Explore first (sibling tickets read from file, Scope end state, `origin/<base>` otherwise, Depends on set), Write bullet on end state, new overlap bullet, Report back.
- CHANGELOG.md: one Unreleased entry.

Grep of commands/, pipelines/, agents/, references/ for "parallel": other hits are gate parallelism, discovery scanners, init, milestone outlines (unchanged, out of scope). No other doc says tagged-item ticket agents run in parallel.

## Spec-gate note (dangling dependsOn)
Both pipeline files state: when a sibling named in `Depends on` ends with no row (too big or needing a design, or relaunched for an overlap and not yet written), the later ticket was written against an end state that will not land; delete it and relaunch its agent once the sibling's outcome is known, so no row carries a `dependsOn` for an id with no row. A relaunched overlap item stays in flight until its relaunch finishes.

## Prose-only Bug-style evidence (scenario: two standalone items name the same file section)
Base prose (pipelines/standalone.md at 17d7a1f): "`run` step 0 does this for every tagged item, in parallel: launch `code-factory:ticket` with the item ..." ; pipelines/docs.md: "`run` step 0 does this with the standalone items, in parallel: ...".
Changed prose (both files): "An item whose files overlap a file named by an item ahead of it launches only after that item's ticket agent has finished, and its launch prompt names the ticket path(s) already written for that file." Disjoint: "items whose named files share nothing with any item still in flight launch in parallel." No-file: "the item launches only after every item ahead of it has finished, and every item behind it waits for it". Overlap: "it writes no ticket; add no row for it, and relaunch it after the sibling's agent has finished, passing the sibling's ticket path." Depends on: "add its row with `dependsOn=<sibling id>`."

## Tests / checks
No unit tests (prose only; no mutation checks applicable). Ran test_allow_coverage.py via unittest discover: 13 tests OK. No codegen/build commands set; lint covers scripts only, none changed.
Pre-existing tests edited: none. Unverified assumptions added: none.

## Invariants
Rules agree across agents: manage.md, both pipelines, ticket.md state the same rule; ticket agent's report matches what the manager acts on (overlap = no ticket, relaunch). Milestone.md and debug.md untouched.

## Out-of-scope findings
None.

Status: needs_review
