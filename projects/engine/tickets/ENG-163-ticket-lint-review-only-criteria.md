# ENG-163: Warn on acceptance criteria proven only by a reviewer reading

- **Type**: Chore
- **Component**: scripts
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable; No owner answer is lost
- **Unverified assumptions**: none
- **LOC estimate**: 25 (one rule in `scripts/ticket-lint.py` spec_checks and its header, one bullet in `agents/ticket.md`, one test case, one CHANGELOG entry)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #216

## Context

In another project, eleven re-specs came from criteria proven only by review reading the diff ("checked by review against the diff", "no component compares ..."), which spec-gate item 2 and the untested-hotspots item already reject. The ticket agent's Write rules never state it, and a `standard` or `high` ticket skips the agent's self-check, so the gap reaches spec-gate. `scripts/ticket-lint.py` `spec_checks` has a `code-search` warning for criteria but nothing for review-only proof.

This is authoring tooling only: no factory runtime behavior changes, the lint's exit code is unchanged (a warning never exits 1), and pre-existing tests keep their assertions.

## Scope

- `scripts/ticket-lint.py`: in `spec_checks`, in the loop over Acceptance criteria beside the `code-search` check, add a warning rule `review-only` for a criterion whose text says it is proven by a reviewer reading. The issue proposes the pattern `(?i)\b(checked by review|review(er)? (confirms|checks|reads)|by reading the (diff|code))\b`; the message says the criterion is proven only by a reviewer reading and tells the author to name a test, the build, or the typecheck that fails. Add the rule to the header's `--spec` rule list in the same style as `code-search`.
- `agents/ticket.md`, Write: one narrow bullet near the existing criteria rules (the "Criteria hold whatever merges first" group): a criterion is proven by a test, the build, the typecheck, or lint, never by a reviewer reading the diff; a claim that code is absent becomes the behavior that would differ if it were present, with a test that fails then. Edit nothing else in the file (a later ticket edits it and `agents/spec-gate.md`).
- `tests/acceptance/test_ticket_lint_spec.py`: add a case beside `test_criteria_warnings` (examples; existing tests keep their assertions).
- `CHANGELOG.md` `## Unreleased`: one entry.
- Searched for what this makes untrue: the unit and acceptance tests that lint tickets (`bot/tests/test_ticket_lint.py`, `tests/acceptance/test_ticket_lint_invariants.py`, `tests/acceptance/test_ticket_lint_spec.py`) use criteria text that does not state review-only proof, so none depends on the change; `docs/guide.md` and `README.md` do not list the lint's `--spec` rules; spec-gate already states the rule (item 2 and the untested-hotspots item), so no other statement of it is stale.

**Out of scope:** `agents/spec-gate.md` and any other change to `agents/ticket.md`; `templates/ticket.md`; making the warning an error; tests of prompt wording.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] With `--spec`, a criterion that states it is proven by review (each phrasing family of the Scope pattern: the checked-by-review form, a reviewer confirming, checking, or reading, and the by-reading-the-diff or by-reading-the-code form, in any letter case) yields a `review-only` warning on that criterion's line, and the lint still exits 0. A test covers each phrasing family as a table and fails if the rule is removed or matches only one phrasing.
- [ ] A criterion that mentions review without claiming review as the proof (for example, one that says the implementer's report records a mutation and review rejects a missing record, or one that names a test) yields no `review-only` warning. A test fails if the pattern is widened to any use of the word "review".
- [ ] Without `--spec`, the rule does not run, as for the other spec rules; a test covers a matching criterion linted without `--spec`.
- [ ] The `review-only` warning is emitted once per matching criterion, and the `code-search` and `stale-number` warnings still fire as before (the existing `test_criteria_warnings` keeps its assertions).
- [ ] `agents/ticket.md` Write states that a criterion is proven by a test, the build, the typecheck, or lint and never by a reviewer reading the diff, and that a claim of absent code becomes a behavior with a test that fails when the code is present.
- [ ] `CHANGELOG.md` `## Unreleased` has an entry for the new warning and the ticket-agent rule.
- [ ] No INVARIANTS.md regressions

## Open questions

none
