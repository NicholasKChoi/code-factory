# ENG-213: Mutation record lists each claim a test's name makes, one break per claim

- **Type**: Chore
- **Component**: agents
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents (`agents/**` edited: the mutation-record rule must read the same in the implementer's record and in review's check of it); Plugin paths stay portable (no absolute path added); Merging stays gated (`agents/**` edited, no PR step touched)
- **Unverified assumptions**: none
- **LOC estimate**: 20 (prose only: the Mutation checks bullet and the mutation paragraph in `agents/implementer.md`, the record check and the name-claims bullet in `agents/review.md`)
- **Depends on**: ENG-212
- **On merge**: none
- **Source**: GitHub issue #290

## Context

`agents/implementer.md` says a claimed case a test's name states is added to the mutation list, but `mutation-items.sh` prints a `test` item as its source line and nothing asks the implementer to split the name into claims, so the rule did not fire and review bounced four tickets for a name claiming what no assertion checks. This makes the claim split a required part of the record, so review can check it row by row. It changes what an implementer report must hold, not what any agent decides about code or what the owner sees.

## Scope

- `agents/implementer.md`, the Mutation checks bullet of Report back (the "plus a row for each case a test's name claims" clause) and the mutation paragraph near the top (the "a claimed case a test's name states is yours to add to that list" sentence): for each `test` item, the record holds one row per claim the test's name makes (each condition, value, order, or state the name states), identified as a claim row with the item's `file:line` and the claim's words, each with its own break that fails on an assertion checking that claim. A claim no break can fail is removed from the name (rename the test) or gets an assertion; the existing rule that a failing-line cell is never empty stays. The implementer reads the name against its claims before building the table, not after.
- `agents/review.md`, the contract check of the mutation record (the paragraph that begins "Every item of the checked unit"): a `test` item whose name makes a claim with no claim row, or whose claim row's failing `file:line` is not an assertion checking that claim, is a blocking `test` finding like a missing item row. Also the bullet "a test whose name claims a check its assertions do not make": it points at the claim rows as the way to find the gap. Review runs no mutation for this.
- Both edits state the claim-row rule the same way, since review reads the implementer's record against it. This ticket depends on ENG-212, which edits the Report back sections of the same two files.
- Searched for other statements of the rule: `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `README.md`, `tests/`, `scripts/`. `references/common.md` Tests ("each case a test's name claims") and `agents/acceptance-test.md` (its own record, "claimed case") state the rule without a row format and stay true; `scripts/mutation-items.sh` is unchanged. No test or doc names the row format.

**Out of scope:** changing `mutation-items.sh` output; having a script split names into claims; making `agents/acceptance-test.md` use the same claim-row format (follow-up if acceptance-test records show the same gap).

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `agents/implementer.md` says the mutation record holds one row per claim a `test` item's name makes, each claim row carrying the item `file:line`, the claim's words, and its own break and failing assertion, and that a claim no break can fail means rename the test or add the assertion (review-checked prose).
- [ ] `agents/review.md` says a name claim with no claim row, or a claim row whose failing assertion does not check that claim, is a blocking `test` finding, and that review runs no mutation for it (review-checked prose).
- [ ] The two files state the claim-row rule consistently and neither contradicts `references/common.md` Tests (review-checked prose).
- [ ] No script, test assertion, or `mutation-items.sh` behavior changes; pre-existing tests keep their assertions.
- [ ] No INVARIANTS.md regressions

## Open questions

none
