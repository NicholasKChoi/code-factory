# ENG-089 review 6

Verdict: **APPROVE**

Branch eng-089-tech-lead-reachability-check, tip 369b56160cc0edd815ef9327642ffc03eff91428, base origin/main 1d2460b872553af1fedc81dca956c41e92dcb9bb. Full review (not delta mode). Type: Chore, prose only.

## Blocking findings

None.

## Spec gaps

None.

## Acceptance criteria

1. Pass - NaN on a key no producer emits: changed prose (agents/tech-lead.md:57-65) requires a cited producer; with none the claim "is a non-blocking note ... does not trigger `NEEDS HUMAN REVIEW`". Base prose at 1d2460b (agents/tech-lead.md:44, "A correctness bug with production impact.") has no reachability condition, so it permits the blocker. Implementer report quotes both with file and base SHA.
2. Pass - a cited producer keeps the blocker (tech-lead.md:57-59), and "Blockers found" (tech-lead.md:79-81) requires the producer (file and symbol) in `what`; "an entry without one is not reported".
3. Pass - tech-lead.md:59-61: "A test is not a producer on its own; it counts only when it drives the input through a production entry point ... not when it calls the function directly with an input production never builds." Implementer report quotes it.
4. Pass - tech-lead.md:61-63 states the note goes in the report's notes, does not trigger `NEEDS HUMAN REVIEW`, and does not withhold the push of the stacked drafts.
5. Pass - tech-lead.md:63-64: "is not a Review focus entry, so it never becomes an untested hotspot or a `NEEDS_SPEC` item."
6. Pass - tech-lead.md:79-81 entry form includes the producer for a correctness category.
7. Pass - grep of agents/, commands/, pipelines/, references/, docs/, README.md for the correctness flag, the entry form, non-blocking notes, and untested hotspots: only tech-lead.md states them. commands/manage.md:1186-1190 (blockers to Needs you with tech-lead's direction; NEEDS_SPEC for hotspots) and agents/spec-gate.md:98-108 (Review focus definition, high risk only) are consistent with the rule.
8. Pass - the flag list (tech-lead.md:43-52) and low-risk fast path (tech-lead.md:67-68) are byte-identical to the base; the new paragraph closes with "This applies to the correctness flag only; the other flags keep their conditions."
9. Pass - CHANGELOG.md Unreleased entry; each clause matches the branch diff (LESSONS CHANGELOG rule rechecked against the whole diff).
10. Pass - no INVARIANTS.md regressions (below).

Chore checks: no tests exist or change; the change alters a gate rule, not owner-visible product behavior, as the ticket frames it.

## Invariants touched

- Rules agree across agents: holds (see criterion 7; no other statement of the rule or entry form exists).
- Merging stays gated: holds; the change narrows what blocks and adds no gh call.
- Plugin paths stay portable: holds; no paths added.
- State upgrades are never skipped: not touched (no template, REPO.md field, or state format change).

spec-checklist: Contracts (verdict words unchanged), Scope (nothing out of scope implemented; the respecThreshold exception is not touched), Naming, and Engine invariant items for agents/** all hold.

## Lint

`commands.lint` exit 0, no output (no scripts changed).

## Bot reconciliation

REPO.md has no `reviewBot` block; skipped.

## UI inspection

Not run: `commands.preview` is empty and the diff has no UI.

## Non-blocking notes

- agents/tech-lead.md:80-81 - "an entry without one is not reported" read in isolation could mean the claim is dropped, while tech-lead.md:61-62 says it is reported as a non-blocking note. In context ("Blockers found") it means not reported as a blocker, which is what the ticket's criterion asks for. Optional clearer wording: "an entry without one is not a blocker and goes in the non-blocking notes."
- A correctness bug that is not input-dependent (wrong on every input) still needs a producer under the rule; any production caller satisfies that, so no gap.

## Coverage

Reviewed: agents/tech-lead.md (whole file), CHANGELOG.md, commit message (no ticket ids or PR numbers). Cross-checked commands/manage.md, agents/spec-gate.md, agents/implementer.md, agents/ticket.md, docs/guide.md, README.md. Review checklist: Every diff and Engine prompts sections applied (no new step, reader, or input introduced). REVIEW.md does not exist. LSP not applicable (prose).
