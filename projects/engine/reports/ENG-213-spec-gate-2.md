# ENG-213 spec-gate report

ticket-lint printed no errors or warnings. All 17 items checked against origin/main.

## Notes (non-blocking)

- Scope item 1: the claim row must keep the failing `file:line` as the last table cell. `scripts/verdict.py` (rule_implementer) checks the last cell of every Mutation checks row for empty, `none`, or `gap`. The ticket says the failing-line cell rule stays, so this is satisfied. The implementer should keep the column order.
- "Identified as a claim row" has no format. An implementer can pick any marker, such as a prefix in the item cell. Review can still judge it by reading, so it is not a gap.
- `agents/acceptance-test.md` (lines 82-106) keeps the older, rowless wording. The ticket names this as out of scope and follow-up. It matches the Rules-agree invariant only because the ticket says so.
- Searched `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `scripts/`, `tests/` for other statements of the rule. The only ones are `agents/implementer.md` lines 73-80 and 156-166, `agents/review.md` lines 92 and 195, `agents/acceptance-test.md`, and `references/common.md` line 212. Scope covers or deliberately excludes each. No tests assert this wording.

## Checks

- Grounded scope: the quoted clauses and paragraphs exist in both files at origin/main.
- Criteria: prose on prompts, so reviewer-confirmed is allowed. No stale numbers.
- Open questions: none.
- Risk: standard is right, since only prose changes.
- Throwaway work: ENG-212 edits other parts of the same Report back sections, and ENG-213 depends on it. No overlap.
- No exception clauses are added against a rule stated elsewhere.

## Verdict
verdict: READY
