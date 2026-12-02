# ENG-217: A reproduced defect in code the diff adds is fixed and blocking, not a follow-up

- **Type**: Chore
- **Component**: agents
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents (`agents/**` edited: the implementer's and review's statements of what counts as out of scope must agree); Plugin paths stay portable (no absolute path added); Merging stays gated (`agents/**` edited, no PR step touched)
- **Unverified assumptions**: none
- **LOC estimate**: 15 (prose only: one paragraph in the Bar of `agents/review.md`, the Implement bullet and the Out-of-scope findings report bullet in `agents/implementer.md`)
- **Depends on**: ENG-213, ENG-214
- **On merge**: none
- **Source**: GitHub issue #300

## Context

Review and the implementer reproduce real defects in code a ticket itself adds, then file them as non-blocking notes or out-of-scope findings because no criterion names the case; each became a follow-up Bug ticket and an owner triage question (seven Bug tickets and four triage items, about $45). This changes which findings block and what an implementer does with them, not what the owner sees.

## Scope

- `agents/review.md`, Bar, after its first paragraph: a defect the reviewer reproduces (a probe, an input, a trace) in a line the diff adds or changes is a blocking `correctness` finding even when no criterion names the case; the direction adds the case with a `criterion: new:` line. A non-blocking note is only for code the diff does not touch, or a suspicion the reviewer could not reproduce. The Bar's "Unsure means a non-blocking note" sentence stays true for the unreproduced case.
- `agents/implementer.md`, Implement bullet "Exactly one ticket. Bugs outside scope go in your report under Out-of-scope findings.", and the Report back bullet "Out-of-scope findings.": a defect in code this ticket adds or changes is not out of scope. The implementer fixes it, covers it with a test, and lists it in the report (file, the case, the test); only a defect in code the diff does not touch is an out-of-scope finding. The implementer does not edit Acceptance criteria for this (no new tag), so it needs no lint change.
- Both edits state the same boundary (code the diff adds or changes versus code it does not touch), since review reads the implementer's report against it. This ticket depends on ENG-213, which edits the same Bar and Report back sections of both files.
- Searched for other statements of the rule: `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `README.md`, `tests/`, `scripts/`. `references/common.md` Reports ("out-of-scope findings (bugs or follow-ups outside your task...)"), `commands/manage.md` (appends out-of-scope findings to triage) and `agents/docs.md` (its own Out-of-scope findings for doc-exposed code bugs) stay true, since "outside your task" already excludes code the diff adds. No test or doc asserts the old wording.

**Out of scope:** changing review verdict mechanics, `scripts/verdict.py`, or manage.md routing; adding a new tag for implementer-added criteria; backfilling the seven existing follow-up tickets.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `agents/review.md` Bar says a defect reproduced in a line the diff adds or changes is a blocking `correctness` finding even when no criterion names the case, the fix direction adds the case with `criterion: new:`, and a note is only for untouched code or an unreproduced suspicion (review-checked prose).
- [ ] `agents/implementer.md` says a defect in code the ticket adds or changes is fixed with a test and listed in the report, and only a defect in code the diff does not touch is an out-of-scope finding; the Implement bullet and the report bullet agree (review-checked prose).
- [ ] The two files draw the boundary identically and neither contradicts `references/common.md` Reports or `commands/manage.md` handling of out-of-scope findings (review-checked prose).
- [ ] No script, test assertion, or ticket-lint rule changes; pre-existing tests keep their assertions.
- [ ] No INVARIANTS.md regressions

## Open questions

none
