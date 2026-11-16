# ENG-037 spec gate 1

Verdict: NEEDS_SPEC

## Gaps

1. Scope, agents/ticket.md - the scope names only the "For a bug" bullet (line 47). The RCA bullet at lines 48-52 also says "A criterion names the test the RCA says must fail before the fix." A prose-only Bug sourced from an RCA hits this second sentence, so an implementer would either leave it contradicting the new rule or guess. Fix: add this bullet to Scope, saying the RCA-sourced criterion follows the same prose-only alternative.

2. Scope, agents/implementer.md - the base-run step (line 71) is followed by checkout.sh scratch `regress-<id>` instructions, and commands/manage.md line 469 lists `implementer (Bug regression check)` as a scratch checkout. The ticket does not say whether a prose-only Bug skips the scratch checkout. A base reading needs only `git show <base>:<file>`. Fix: Scope states that a prose-only Bug creates no `regress-<id>` checkout and reads the base prose with `git show <base>:<path>`. Either list commands/manage.md line 469 for a wording tweak ("when a regression test runs") or state that it stays unchanged.

3. Acceptance criteria, first criterion - "the four statements agree on what it is, what the implementer records, and what review checks" is not observable. Fix: require each of the four statements to include these same three elements: (a) Context says the change is prose only; (b) the criterion names a concrete input scenario and the behavior the corrected prose must produce; (c) the implementer's report quotes the base prose (with file and base SHA) and the changed prose, and review treats a missing or non-discriminating record as a `test` finding.

4. Acceptance criteria, fourth criterion - the finding type is left as "matching the finding type it uses". Review.md already uses `test` for a missing regression record (line 94). State "`test`" directly, so the implementer does not have to infer it.

5. Type - the ticket is a Chore, and the Chore rule in review.md says no behavior the owner sees changes. This edit changes what the gates require, which the owner does see in ticket and review output. It is not a blocker, but state in Context why Chore fits. Otherwise review may file a `contract` finding.

No other gaps found: the named files and sections exist at origin/main. Risk, On merge, and Unverified assumptions are consistent for a prose-only change. The doc-search criterion is a doc-wording search, which is allowed. The repo-wide grep for "regression" found no unconditional doc statement outside the four files and commands/manage.md:469. No test reads the four prose files. scripts/ticket-lint.py has no Bug-test rule and is already out of scope.

## Notes

- The ticket's source, BACKLOG.md, is not on origin/main. This is not blocking; the item text is quoted in Source.
