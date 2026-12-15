# ENG-239 spec-gate report 2

Read at origin/main. Lint: 0 errors, 1 warning (review-only criterion 1, judged below: allowed, the criterion is on prose no test can run).

## Notes

- Grounding holds: `commands/manage.md` Mode `babysit <PR>` has the "Anything else" bullet and a five-verdict list. `agents/babysitter.md` step 1 has the three stop texts quoted in the ticket. `code-factory:babysitter` has a single launch site (manage.md, the "Anything else" bullet), so one new route covers every caller.
- Risk `standard` is right (prose, no criticalPaths symbol). No input validation, no Rule exception clauses added, and the Unverified assumption is listed.
- Criterion 1's review-only quote check is acceptable for a prose-only Bug.

## Spec gaps

- Scope, Size budget, and criterion 4 - they say the file is within 5 bytes of `MANAGE_LIMIT` (175146 vs 175141), that the limit must never be raised, and that the added bullet must be offset by tightening prose. The ticket Depends on ENG-238, which resets `MANAGE_LIMIT` to a round figure with real headroom and rewrites the "only lowered" rule (ENG-238 Scope, `budget_failure` text). After ENG-238 the offset requirement and the "lower the constant only if the file ends smaller" rule are false or pointless, and an implementer would either trim unrelated prose needlessly or contradict ENG-238 - proposed fix: drop the offset requirement and rewrite criterion 4 as "`test_manage_md_is_within_its_limit` passes with assertions unchanged and `MANAGE_LIMIT` not edited", keeping only a "keep the bullet short" note. Drop the 5-byte figure, which goes stale. [mechanical]
- Scope, log line - "log the report's reason in the run log ... do not invent a new log class" does not say which existing class. The neighbouring routes use `#<PR> babysit: <word>` lines and `issue:` lines, so an implementer would guess - proposed fix: name the existing class to use (for example `#<PR> babysit: <report text>`) and say whether a handoff item is added (the ticket says none). [mechanical]
- Docs / Scope "No doc edit" - false for one statement. `commands/manage.md` drive-line retirement (around line 359-362, kind `ci`) lists how babysit ends for a `ci` line: "GREEN and any merge it makes, an exit 124, a denied call, or an ESCALATE". A step-1 stop is a new end of babysitting that this list omits, so its line may not retire cleanly - proposed fix: add that sentence to Scope, extended to include the step-1 stop, keeping the size offset in mind. [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 3 owner=0 mechanical=3
