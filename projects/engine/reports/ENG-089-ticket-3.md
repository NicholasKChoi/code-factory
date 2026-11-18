# ENG-089 ticket report 3 (re-spec 1)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-089-tech-lead-reachability-check.md
Lint: ticket-lint exit 0.

Summary: Chore, component agents, about 15 lines of prose in `agents/tech-lead.md`, no dependencies, Risk standard, On merge none. I folded in all three spec-gate-2 gaps and its hotspot note:
1. The producer rule now covers the correctness flag only. Concurrency and open-question are named as unchanged in Out of scope and in the unchanged-flags criterion.
2. A producer is a caller or data source reachable in production. A test counts only when it drives the input through a production entry point. A new prose-only scenario criterion covers a direct-call test that does not count and a test through the production caller that does.
3. A new criterion covers the producer in the "Blockers found" entry form.
4. Spec-gate's note: a new Scope line and criterion say a claim demoted to a non-blocking note is not a Review focus entry, so it never becomes an untested hotspot or a `NEEDS_SPEC` item.

I also corrected the Source path to `$FACTORY_DIR/discovery/standalone-2026-11-17-5.md`, where the file actually lives. I added a Re-spec 1 history section.

Diagrams: none (single component).

Open questions: none.

Overlap with existing tickets: none.

No scratch checkout was made. Files were read at origin/main after fetching.
