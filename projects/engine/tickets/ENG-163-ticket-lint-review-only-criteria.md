# ENG-163: Warn on acceptance criteria proven only by a reviewer reading

- **Type**: Chore
- **Component**: scripts
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable; No owner answer is lost; State upgrades are never skipped
- **Unverified assumptions**: none
- **LOC estimate**: 35 (one rule in `scripts/ticket-lint.py` spec_checks and its header, one bullet and one sentence in `agents/ticket.md`, one sentence in `agents/spec-gate.md` item 2, test cases, one CHANGELOG entry)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #216

## Context

In another project, eleven re-specs came from criteria on runnable code proven only by review reading the diff ("checked by review against the diff", "no component compares ..."). No agent rejects that at `standard` risk: spec-gate item 2 accepts an outcome "a test or reviewer can confirm", and only item 16 (`high` risk) rejects review-only proof; the ticket agent's Write rules do not state it either, and a `standard` or `high` ticket skips the agent's self-check. `scripts/ticket-lint.py` `spec_checks` has a `code-search` warning for criteria but nothing for review-only proof. (respec 1) Review reading stays the proof for text no test can run: repo `CLAUDE.md` forbids tests of prompt wording, the prose-only Bug rule (`agents/ticket.md` Explore, `agents/review.md` test-record bullet) has review check the quoted base and changed prose, and `agents/review.md` Docs reads each changed sentence against the code.

This is authoring tooling and gate prose only: no factory runtime behavior changes, the lint's exit code is unchanged (a warning never exits 1), and pre-existing tests keep their assertions.

## Scope

- `scripts/ticket-lint.py`: in `spec_checks`, in the loop over Acceptance criteria beside the `code-search` check, add a warning rule `review-only` for a criterion whose text says it is proven by a reviewer reading. The issue proposes the pattern `(?i)\b(checked by review|review(er)? (confirms|checks|reads)|by reading the (diff|code))\b`. (respec 1) The message says the criterion is proven only by a reviewer reading, tells the author to name a test, the build, the typecheck, or lint that fails for a criterion on runnable code, and says a criterion on text no test can run (a prompt, a doc, a prose-only Bug's prose) may keep its review-checked form. Add the rule to the header's `--spec` rule list in the same style as `code-search`; the header lists exactly the phrasings the pattern matches (no fewer, no more). The pattern also matches a mention that is not a proof claim ("review checks that record"); that noise is accepted because the rule only warns, and a ticket author states in its report why a warning stands.
- (respec 1) `agents/ticket.md`, Write, the "Criteria hold whatever merges first" group: one bullet stating the rule with its carve-out. A criterion on runnable code (a script, a migration, bot code, a hook, anything a test can execute) is proven by a test, the build, the typecheck, or lint, never by a reviewer reading the diff; a claim that such code is absent becomes the behavior that would differ if it were present, with a test that fails then. A criterion on text no test can run (an agent, command, or pipeline prompt, a doc, a template, a prose-only Bug's prose) keeps its review-checked form: a prose-only Bug takes the input-scenario criterion of the Explore bullet, and a Docs ticket names each claim review reads against the code. The carve-out does not cover logic the "Logic a reviewer would have to check by eye" bullet moves into a script on a `high` ticket.
- (respec 1) `agents/ticket.md`, Write, the "Logic a reviewer would have to check by eye" bullet: its sentence that on a `high` ticket "review reads it" does not meet the rule must no longer read as allowing review reading of runnable code on a lower-risk ticket; it keeps its meaning for logic in text no test can run (on `high`, move it into a script). Edit nothing else in the file: ENG-165 edits the `Type` and `Milestone` bullet.
- (respec 1) `agents/spec-gate.md`, Check, item 2 (Testable criteria): its "a test or reviewer can confirm" statement takes the same rule and carve-out as the `agents/ticket.md` bullet, so a criterion on runnable code met only by a reviewer reading is a gap at every risk, while a criterion on text no test can run may be reviewer-confirmed. Item 16 stays as is (it agrees: it is stricter, for `high` hotspots). Edit nothing else in the file: ENG-165 edits item 13 and ENG-150 edits Report back.
- `tests/acceptance/test_ticket_lint_spec.py`: add cases beside `test_criteria_warnings` (examples; existing tests keep their assertions).
- `CHANGELOG.md` `## Unreleased`: one entry covering the warning, the unchanged exit code, the new ticket-agent rule with its carve-out, and the spec-gate item 2 change; it lists exactly the phrasings the pattern matches.
- (respec 1) Searched every statement of the criterion-proof rule (`agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `README.md`, `templates/`) and the lint tests:
  - edited above: `agents/spec-gate.md` item 2, and the `agents/ticket.md` "Logic a reviewer would have to check by eye" bullet;
  - agree and stay unchanged: `agents/spec-gate.md` item 16; `agents/ticket.md` "Acceptance criteria are observable and testable" bullet and the prose-only Bug sentence of the Explore bullet; `agents/review.md` test-record bullet (prose-only Bug record) and Docs bullet; `references/common.md` Processes ("review checks that record", where the proof is the implementer's run); `commands/manage.md` Chore review condition; `templates/spec-checklist.md` (review checklist items, not acceptance criteria);
  - tests: `bot/tests/test_ticket_lint.py`, `tests/acceptance/test_ticket_lint_invariants.py`, and `tests/acceptance/test_ticket_lint_spec.py` use criteria text that does not state review-only proof, so none depends on the change; no test asserts prompt wording;
  - docs: `docs/guide.md` and `README.md` do not list the lint's `--spec` rules or the criterion-proof rule.

**Out of scope:** any other edit to `agents/spec-gate.md` or `agents/ticket.md`; `agents/review.md`; `templates/ticket.md`; making the warning an error; telling prose criteria from code criteria in the lint; tests of prompt wording.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] (respec 1) With `--spec`, a criterion that states it is proven by review (each phrasing family of the Scope pattern: the checked-by-review form, a review or reviewer confirming, checking, or reading, and the by-reading-the-diff or by-reading-the-code form, in any letter case) yields a `review-only` warning that names that criterion's line, and the lint still exits 0. A table test covers each phrasing family; it fails if the rule is removed, matches only one phrasing, reports a line other than the criterion's, or reports the rule as an error (the exit code then goes non-zero).
- [ ] A criterion that mentions review without claiming review as the proof (for example, one that says the implementer's report records a mutation and review rejects a missing record, or one that names a test) yields no `review-only` warning. A test fails if the pattern is widened to any use of the word "review".
- [ ] Without `--spec`, the rule does not run, as for the other spec rules; a test covers a matching criterion linted without `--spec`.
- [ ] The `review-only` warning is emitted once per matching criterion, and the `code-search` and `stale-number` warnings still fire as before (the existing `test_criteria_warnings` keeps its assertions).
- [ ] (respec 1) The `review-only` message names the test, build, typecheck, and lint as the proof for a criterion on runnable code and says a criterion on text no test can run may keep its review-checked form; the header's rule entry and the CHANGELOG entry name the same phrasings the pattern matches.
- [ ] (respec 1) `agents/ticket.md` Write states that a criterion on runnable code is proven by a test, the build, the typecheck, or lint and never by a reviewer reading the diff, that a claim of absent code becomes a behavior with a test that fails when the code is present, and that a criterion on prompt, doc, or prose-only Bug text keeps its review-checked form (except logic a `high` ticket moves into a script). Reviewer-confirmed: the implementer's report quotes the bullet.
- [ ] (respec 1) `agents/spec-gate.md` item 2 states the same rule and carve-out, and no statement found by the Scope search (in `agents/ticket.md`, `agents/spec-gate.md`, `agents/review.md`, `references/common.md`) allows review reading as the only proof of a criterion on runnable code or forbids it for a prose-only Bug or Docs criterion. Reviewer-confirmed: the implementer's report quotes each edited statement.
- [ ] `CHANGELOG.md` `## Unreleased` has an entry for the new warning, the ticket-agent rule, and the spec-gate item 2 change.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-27

- Underspecified: the ticket claimed spec-gate already rejected review-only proof and prescribed a ticket-agent bullet with no carve-out, which contradicted spec-gate item 2 and the prose-only Bug and Docs rules (review 4, "Rules agree across agents"); the exit-0 and line claims had no test that could fail on them.
- Changed: the `agents/ticket.md` bullet now limits the rule to runnable code with a carve-out for text no test can run; `agents/spec-gate.md` item 2 and the `agents/ticket.md` high-risk sentence come into scope to agree; the lint message, header, and CHANGELOG must state the carve-out and the exact phrasings; criterion 1 now requires the line and exit-code breaks.
- Still stands on `eng-163-lint-review-only-criteria`: the `review-only` rule and its pattern in `spec_checks`, the three tests (extend the table test for line and exit code), the header entry and CHANGELOG entry (reword); the `agents/ticket.md` bullet is reworded in place.
