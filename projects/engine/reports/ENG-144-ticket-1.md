# ENG-144 ticket report 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-144-fold-mechanical-spec-gaps-in-one-pass.md

Chore, Milestone none, Risk standard, about 40 lines of prose, no dependencies. ticket-lint --spec exits 0. Overlap with ENG-143: none (that one touches rebase.sh and manage.md Rebases and Rework; this touches the Re-spec route and Risk and model choice).

Scope: (1) agents/ticket.md runs spec-gate items 2, 11, 17 as real searches for every risk and lists every site in Scope; in Re-spec, one named site triggers a search of the whole pattern. (2) agents/spec-gate.md items 2, 11, 17 name all missing sites in one report, and Gaps get a `mechanical` mark (adds a site, adds a criterion for a case Scope already states, or fixes wording; no decision) carrying the exact fix. (3) commands/manage.md: an all-mechanical gap list re-specs on sonnet, otherwise opus; the spec check after re-spec stays. (4) CHANGELOG, and docs/guide.md only if it disagrees.

Decision made without asking: the ticket does NOT let an all-mechanical re-spec skip the next spec-gate round. That would change the Gate order state machine (high risk, needs tested script logic) and is the owner's call. It is listed under Out of scope. The savings here come from fewer rounds (sites listed up front, all in one gate report) and a cheaper sonnet re-spec. The backlog item's "RCA to confirm cycles each bounce cost" is also out of scope.

Diagram: none required. Open questions: none. Prose-only, so no regression test; criteria state end-state wording.

Lint fix: added the invariant "Merging stays gated" to Invariants (agents/** path).
