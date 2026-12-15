# ENG-239 spec-gate 4

Base: origin/main (fetched). Lint: exit 0, two review-only warnings (criteria 1 and 3 on `commands/manage.md` prose). Both are criteria on prose no test can run, so review confirmation is allowed. Judged per item 2.

## Checks

1. Grounded: Mode `babysit <PR>` and its "Anything else" bullet exist at `commands/manage.md` ~2203. The drive-line retirement `ci`, `auto-merge` entry exists at line 359-361. The step-1 stop texts (`agents/babysitter.md` lines 24-26) match the ticket's quotes.
2. Testable: prose-only criteria are reviewer-confirmed, which is allowed for prose. The size criterion is runnable (`test_load_budget.py`, `MANAGE_LIMIT` = 175146 at base). The ticket quotes no stale numbers. No existing test asserts the verdict list.
3. Open questions: none.
4. Invariants: named; no contradiction.
5. Contracts: the run-log class `#<PR> babysit: <text>` matches the existing `#<PR> babysit: GREEN at <SHA>` form.
6. Size: about 8 LOC. Dependencies are stated. The limit is 5 bytes above the base size (175141 against 175146). The ticket depends on ENG-238, which resets the limit with headroom, so the unedited-limit criterion is satisfiable once ENG-238 integrates.
10. Risk `standard` fits: prose in a command file, no criticalPaths symbol changed.
11. Docs: the only statement listing how babysit ends for `ci` is line 360, and it is in Scope. A grep of agents, commands, pipelines, references, docs and scripts found no other copy. `docs/guide.md` needs no change.
13. Correct as written: the quotes match the base. Not a Chore.
14. No overlap found with other open tickets. ENG-234, 236 and 237 touch other manage.md sections.
15. The one unverified assumption (the manager model reading the free-text report) is listed.
16. Not required (`standard`).
17. No exception clause is added against a stated rule.

## Notes

- Keep the new bullet and the retirement edit within ENG-238's headroom; the implementer should run `test_load_budget.py` after rebasing onto the dependencies.

## Verdict
verdict: READY
