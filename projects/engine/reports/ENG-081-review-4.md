# ENG-081 review 4

- Branch: eng-081-mutation-check-tables-and-assertions, tip 3b617ffae76702f47647b0a1f31bb4ba3990740d, base origin/main (7f40dca). Full review (not delta mode).
- Type: Chore (prompt text only).

**Verdict: REQUEST CHANGES**

## Blocking findings

1. `references/common.md:195-196` - contract / invariant (Rules agree across agents) - (text) - The new sentence says "a row or assertion that no break can fail is dead and is deleted". The implementer (`agents/implementer.md:73-74`) and acceptance-test (`agents/acceptance-test.md:72-74`) paragraphs say "A test, row, or claimed case that still passes is rewritten or deleted; an assertion no break can fail is deleted." So for a dead row, common.md mandates deletion where both agents allow a rewrite, and common.md drops the claimed case from the consequence. Both agents and review read common.md Tests, so an implementer following it deletes a row whose case a criterion needs instead of fixing its input. Acceptance criterion 4 requires common.md to agree with the implementer wording; the implementer's Doc claims entry ("Matches the implementer/acceptance-test paragraphs") is not true as written.
   Direction: replace lines 195-196 verbatim with:
   "A mutation check covers each table row, each case a test's name claims, and each assertion, not the whole test: a row or claimed case that no break can fail is dead and is rewritten or deleted, and an assertion no break can fail is deleted."
   Facts kept: covers each table row; each case a test's name claims; each assertion; not the whole test; a dead unit is called dead; an assertion no break can fail is deleted. Fact changed (the defect): a dead row is "rewritten or deleted", not only deleted, and the claimed case is included.

## Spec gaps

None.

## Acceptance criteria

- [pass] implementer.md states the break per table row, claimed case, and assertion, and that an assertion no break can fail is deleted (`agents/implementer.md:69-74`).
- [pass] acceptance-test.md states the same unit; undo steps `git checkout -- <file>` and `git diff --exit-code` on non-test files kept (`agents/acceptance-test.md:68-74`).
- [pass] Both Report back "Mutation checks" lines ask per table row, claimed case, and assertion, with the assertion that failed (`agents/implementer.md:132-133`, `agents/acceptance-test.md:86-87`).
- [fail] common.md Tests agrees with the implementer wording: see finding 1. review.md, tech-lead.md, spec-gate.md, ticket.md: none states the unit as a whole test (review.md:170-174 refers to common.md Tests; spec-gate.md:86 and ticket.md:170 only require a mutation criterion to be able to fail); no edit needed there.
- [pass] CHANGELOG.md `## Unreleased` entry present; each clause matches the diff (it understates the Report back line, which also lists assertions, but claims nothing the diff does not do).
- [pass] No script changes; `commands.lint` (bash -n, py_compile, shellcheck -S warning) exit 0 at the tip. No absolute plugin path in agents/, commands/, pipelines/, references/.
- [pass, pending finding 1] No INVARIANTS.md regressions, except as noted.

Chore check: no owner-visible behavior change outside the prompt rules, no pre-existing test edited.

## Invariants touched

- Rules agree across agents (agents/**, references/**): does not hold until finding 1 is fixed. The implementer and acceptance-test statements agree with each other.
- Plugin paths stay portable: holds.
- Merging stays gated: holds (no gh calls added).
- State upgrades never skipped: not touched (no REPO.md field or state format change).

## Bot reconciliation

REPO.md has no `reviewBot` block; skipped.

## Non-blocking notes

- `agents/review.md:170` still words its Bar as "a test ... that cannot fail". It cites common.md Tests, which now carries the per-row/per-assertion unit, so it reads consistently; making the Bar name rows explicitly would change review's blocking rules, which the ticket puts out of scope.
- "A ... claimed case that still passes is rewritten or deleted" (implementer.md:73, acceptance-test.md:73): deleting a claimed case in practice means renaming the test; acceptable as written.

## Coverage

Reviewed: the full diff (CHANGELOG.md, agents/acceptance-test.md, agents/implementer.md, references/common.md); grepped agents/, commands/, pipelines/, references/, docs/, README.md for other statements of the mutation rule. Applied spec-checklist (Engine invariants items for agents/** and references/**), LESSONS.md CHANGELOG entry rule, and REPO.md Review checklist (Every diff, Engine prompts). No REVIEW.md in the repo. No UI; inspection not applicable. No LSP needed (prose only). Nothing I could not review.
