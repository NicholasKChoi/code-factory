# ENG-126 spec-gate report

**Verdict: READY**

ticket-lint printed no errors or warnings.

## Checks
- Grounded scope: the quoted bullet "Search the unit and acceptance tests for what the change alters" is at `agents/ticket.md` Write (line 135 at origin/main). Spec-gate Check item 2 holds the matching sentence, "When the change alters something tests may depend on ...". `CHANGELOG.md` has `## Unreleased`.
- Other statements of the search list: I grepped `agents/`, `commands/`, `pipelines/`, `references/` and `templates/` for "testid", "storage key", "existing tests" and "depends on the change". Only `ticket.md` and `spec-gate.md` state the list. `review.md`, `implementer.md`, `suite.md` and `acceptance-test.md` mention only the rule for existing tests, which does not change. Scope 3 therefore leaves nothing stale.
- Criteria: prose-only, and the Allow-header scenario in criterion 1 is checkable. Criterion 2 contains a negative search over prose, which is allowed for doc and comment wording. No stale-number criteria.
- Invariants: "Rules agree across agents" is named and handled, since both agents get the same trigger.
- Risk `standard`: right for a prose-only change. No criticalPaths or strongModelTriggers apply. Open questions: none. On merge `none`: right. Unverified assumptions `none`: right. No overlap with other tickets found.

## Notes (non-blocking)
- The existing rule says "any other test keeps its expected value and pins the old setting". A whole-set test that is not a test of the changed behavior has no old setting to pin when a member is added. The implementer may need to word the ticket-agent bullet so such a test is covered by "new expected value". Scope already says the rule itself is out of scope, so this is only a wording hint.
