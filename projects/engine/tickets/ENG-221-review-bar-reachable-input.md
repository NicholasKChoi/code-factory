# ENG-221: Limit review's reproduced-defect blocker to inputs production code can reach

- **Type**: Chore
- **Component**: agents
- **Milestone**: none
- **Priority**: low
- **Risk**: standard
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: none
- **LOC estimate**: 3 (one sentence in the Bar section of `agents/review.md`; prose only)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md follow-up of ENG-217 (ENG-217 review report note 1)

## Context

`agents/review.md` Bar makes a defect the reviewer reproduces with "a probe, an input, a trace" a blocking `correctness` finding, while `agents/tech-lead.md` ("A correctness-bug blocker must name a producer of the claimed bad input") downgrades an input no production code can produce to a non-blocking note. The two gates disagree, so review can block on a case tech-lead then drops. This aligns the review paragraph with the tech-lead rule and changes no script, test, or code.

## Scope

- `agents/review.md`, `## Bar`, the paragraph starting "A defect you reproduce": state that the input of a reproduced defect must be one production code can reach (a caller or data source reachable in production, as tech-lead's rule defines a producer), and that a defect reproduced only with an input no production code can produce is a non-blocking note. Keep the paragraph's other statements (blocking when no criterion names the case, the `criterion: new:` fix direction, the note for untouched code or unreproduced suspicion).
- Searched `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `README.md` for other statements of the reproduce-and-block rule: only the `agents/review.md` Bar paragraph states it; `agents/tech-lead.md` already holds the producer rule and needs no edit. No test pins this wording (and none may be added).

**Out of scope:** changing tech-lead's rule; the review report format; any other Bar bullet.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] The `agents/review.md` Bar paragraph on reproduced defects says the input must be one that production code can reach, and that an unreachable input yields a non-blocking note (review-checked prose).
- [ ] The paragraph's other statements are unchanged in meaning, and it agrees with `agents/tech-lead.md`'s producer rule without restating it at length.
- [ ] No behavior changes: no script, test, or other agent file is edited, and pre-existing tests keep their assertions.
- [ ] No INVARIANTS.md regressions

## Open questions

none
