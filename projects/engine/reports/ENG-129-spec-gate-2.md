# ENG-129 spec gate (report 2)

Verdict: NEEDS_SPEC

Base read at origin/main (fetched); ENG-124 and ENG-125 read from their tickets (end state per their Scope).
ticket-lint: no errors, no warnings (rc=0).

## Gaps

1. Testable criteria / Scope (implementer bullet) - self-contradiction. Scope says an item no break failed "is listed as unchecked, and an unchecked item is deleted or rewritten before the report, so the report lists none." The report cannot both list unchecked items and list none. An implementer would guess whether the record has an "unchecked" section. Fix: drop the "listed as unchecked" clause; say every test, row, claimed case, and assertion is matched to a failing break, and one with no failing break is deleted or rewritten before the report, so the record has no unmatched item.

2. Grounded scope / criteria - "every test the branch adds or edits" is wider than the rule it extends. Current implementer.md Unit tests says "for each test you write", and review.md line 88 allows pre-existing tests to be edited under the ticket's rule for existing tests (a one-line expected-value update). Requiring a failing break for every row and assertion of an edited pre-existing test, and making review file a blocking `test` finding on it, is a new obligation the ticket does not decide. Fix: state the unit as "each test the diff adds, and each row, claimed case, or assertion the diff adds or changes", and use the same wording in all three agents.

3. Review scope - which record review reads is ambiguous. Scope has review check "the implementer's mutation record against the tests the diff adds or edits". But acceptance-test authors tests too (review.md line 12), and its mutation record lives in its own report (Report back, line 90), not the implementer's. Under the ticket as written, review would find a "missing record" on every acceptance-test-authored test, or an implementer would be asked to vouch for tests it did not write. Fix: say review matches each added test against the record in the report of the agent that wrote it (implementer, or acceptance-test for the tests it wrote, plus an implementer-run spec), and name where review gets the acceptance-test report, or say review checks only implementer-written tests and acceptance-test's own record stays as today.

## Notes

- Dependencies are stated (ENG-125, which depends on ENG-124); the "keep ENG-124/125 content" criterion is checkable only once both merge, which the Depends on covers.
- review.md placement: "Every pre-existing test the diff edits" is at line 88 in `## 1. Contract`; the Bar (line 162) lists always-blocking `test` findings and is the natural home for the new rule if you want it blocking by construction. The ticket's "wherever the record checks sit" is fine.
- Grep for "mutation" at base confirms the ticket's list: common.md (lines 137, 198), spec-gate.md, ticket.md need no change; review.md line 44 and 175 mention the record and should be reread for consistency after the edit.
- Other checks (invariant named, risk standard for prose-only, no open questions, On merge none, no diagram needed, no throwaway overlap since ENG-124/125 edit the same items in place) pass.
