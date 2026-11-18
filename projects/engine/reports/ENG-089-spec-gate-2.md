# ENG-089 spec-gate report (2)

Read at origin/main (fetched). Ticket: tickets/ENG-089-tech-lead-reachability-check.md.

**Verdict: NEEDS_SPEC**

## Gaps

1. Scope vs criterion 5 - Scope item 1 extends the producer rule to "any other flag whose harm depends on a
   particular input or state", but Out of scope and criterion 5 hold the invariant, irreversibility, security,
   contract-break and blast-radius conditions unchanged. That leaves only correctness, concurrency and
   open-question as candidates, and the ticket never says whether concurrency is included. An implementer
   would guess. Fix: drop the parenthetical so the rule applies to the correctness flag only, or name the
   extra flags (for example concurrency) and keep criterion 5 consistent with that list.
2. Scope item 1 - "a caller, data source, or test in the diff or the base" - a test can feed an input
   production never produces, which defeats "production impact" (the flag's own wording at
   agents/tech-lead.md:44). Fix: the producer is a caller or data source reachable in production; a test counts
   only if it exercises the production entry point. Say which.
3. Acceptance criteria - the "Blockers found" change (Scope item 2: the entry form gains the producer for a
   correctness category) has no criterion. Fix: add "the `Blockers found` entry form in agents/tech-lead.md
   includes the producer (file and symbol) for a correctness category" (doc-wording, so a text check is allowed).

## Checked and fine

- Grounded: "Flag only these" (tech-lead.md:39-55), "Blockers found" (:66-69) exist; the non-blocking-notes
  sentence (:55) and the report's "non-blocking notes" (:228) exist, so "where the note goes" has a place.
- Other statements: grep of agents/, commands/manage.md, pipelines/, docs/guide.md, README.md found no
  restatement of the correctness flag or the entry form. manage.md:1187 only says each blocker goes under
  Needs you with tech-lead's direction, which the rule does not contradict. The scope grep may legitimately
  find nothing to change.
- Prose-only handling matches templates/ticket.md (scenario criterion, base and changed prose quoted).
  No test depends on the change; no code, so no mutation or input-validation concerns.
- Invariants named correctly. Open questions none. Depends on none. On merge `none` is valid.
  CHANGELOG entry is in Scope.
- Risk standard is defensible: no criticalPaths entry covers agents/tech-lead.md and it adds no code.
  A strict reader could argue the merge-gate rule counts as "behavior an invariant guards"
  (Merging stays gated), but the change only narrows blockers.

## Notes

- Criterion 1 says the base prose "permits" a blocker; accurate (tech-lead.md:44 has no reachability condition).
- Keep the new rule from conflicting with "Untested hotspots": a note-only claim should not become a Review
  focus entry or a NEEDS_SPEC item.
