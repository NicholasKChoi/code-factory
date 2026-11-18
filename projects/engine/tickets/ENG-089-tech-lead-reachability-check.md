# ENG-089: Require tech-lead to trace a correctness blocker to a real producer

- **Type**: Chore
- **Component**: agents
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents (`agents/tech-lead.md` blocker rules; the other agents and `commands/manage.md` that describe what tech-lead blocks on); Merging stays gated (the change only narrows what blocks a merge and adds no gh call)
- **Unverified assumptions**: none
- **LOC estimate**: 15 (agents/tech-lead.md prose only; no code)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #68; discovery report `$FACTORY_DIR/discovery/standalone-2026-11-17-5.md`

## Context

The tech-lead gate is tuned against false positives, but its "correctness bug with production impact" flag (`agents/tech-lead.md`, "Flag only these") does not require the claimed bad input to be reachable. In one run (issue #68) it blocked a ticket because a tooltip could show NaN on undefined series keys, though the function that feeds it never emits those keys; the blocker forced a rework that took the ticket to its rework cap. This is a Chore: it changes a gate's blocking rule, not behavior the owner sees in a product. The change is prose only (no script, migration, or code a test can run).

## Scope

- `agents/tech-lead.md`, "Flag only these": for the correctness-bug flag only, require the report entry to name a real producer of the claimed bad input. (respec 1) A producer is production code that can supply that input: a caller or data source reachable in production, in the diff or the base, cited by file and symbol. A test is not a producer on its own; it counts only when it drives the input through a production entry point (the same caller or data source a user or job would hit), not when it calls the function directly with an input production never builds. A claimed bad input with no cited producer is not a blocker; it is reported as a non-blocking note (the section already has non-blocking notes for micro-functions and narration comments). State where the note goes so it does not stop the merge or push-nothing path.
- (respec 1) `agents/tech-lead.md`, "Untested hotspots": a correctness claim demoted to a non-blocking note is not a Review focus entry, so it never becomes an untested hotspot or a `NEEDS_SPEC` item. Add this where the section or the note rule makes it clear.
- `agents/tech-lead.md`, "Blockers found": the `file:line - category - what - why a human must decide - direction` entry form gains the producer for a correctness category, so a blocker without one is visibly malformed. Scope names no replacement wording.
- Every other place that states what tech-lead blocks on and that the new rule makes incomplete: grep `agents/`, `commands/manage.md`, `pipelines/`, `docs/guide.md`, `README.md`, and the tech-lead description frontmatter for the correctness flag and the blocker entry form, and update each statement the rule contradicts or omits. A grep at the base found none (for example `commands/manage.md` only says each blocker goes under Needs you with tech-lead's direction, which the rule does not contradict), so this may change nothing.
- `CHANGELOG.md`: an entry under `## Unreleased`.
- Tests: none; prose only (see the criterion below).

**Out of scope:** the `respecThreshold` exception the issue also proposes (no re-spec when the latest rework comes straight from a board answer; it is a manager rule in `commands/manage.md` and `templates/PROJECT.md` and a separate judgment, to come as its own ticket if the owner wants it); changing the invariant, irreversibility, concurrency, security, open-question, contract-break, or blast-radius flags; the `low`-risk fast path; review or spec-gate rules.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] Prose-only scenario: a batch diff in which a function renders `NaN` for a key that no producer in the diff or base ever emits (the producer function builds rows only from existing keys). Under the changed prose tech-lead reports no blocker and records the claim as a non-blocking note; under the base prose the correctness flag permits a `NEEDS HUMAN REVIEW` blocker. The implementer's report quotes the base prose (file and base SHA) and the changed prose.
- [ ] The same scenario where a cited producer does emit the bad key stays a blocker, and the entry names that producer (file and symbol); the changed prose says a blocker for a correctness bug without one is not reported.
- [ ] (respec 1) Prose-only scenario: the only source of the bad key is a unit test that calls the rendering function directly with it, while every production caller builds rows only from existing keys. Under the changed prose that test is not a producer and the claim is a non-blocking note; the same key supplied by a test that goes through the production caller does count. The implementer's report quotes the changed prose that decides both cases.
- [ ] `agents/tech-lead.md` states where an uncited claim goes (a non-blocking note) and that it neither triggers `NEEDS HUMAN REVIEW` nor withholds the push of the stacked drafts.
- [ ] (respec 1) `agents/tech-lead.md` states that a claim demoted to a non-blocking note is not a Review focus entry and does not produce an untested hotspot or a `NEEDS_SPEC` report.
- [ ] (respec 1) The "Blockers found" entry form in `agents/tech-lead.md` includes the producer (file and symbol) for a correctness category.
- [ ] No doc under `agents/`, `commands/`, `pipelines/`, `docs/`, or `README.md` states the correctness-bug blocker or the blocker entry form in a way that contradicts or omits the producer rule.
- [ ] (respec 1) The producer rule applies to the correctness flag only: the invariant, irreversibility, concurrency, security, open-question, contract-break, and blast-radius flags' conditions are unchanged, and the `low`-risk fast path is unchanged.
- [ ] `CHANGELOG.md` `## Unreleased` has an entry that states what the branch changes.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-17

- Underspecified: the rule's reach ("any other flag whose harm depends on an input") conflicted with the unchanged-flags criterion and left concurrency undecided; a test counted as a producer even when production never builds the input; the "Blockers found" change and the hotspot interaction had no criterion.
- Changed: the rule covers the correctness flag only (concurrency and open-question named as unchanged); a producer is production-reachable code, a test counts only through a production entry point; added criteria for the test-only scenario, the entry form, and keeping demoted notes out of Review focus and `NEEDS_SPEC`. Source path corrected.
- Branch work: no branch exists yet; nothing to carry over.
