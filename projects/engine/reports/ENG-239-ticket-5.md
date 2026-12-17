# ENG-239 ticket report 5 (re-spec 2)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-239-babysit-step1-stop-route.md

Folded in the owner answer (headroom rule):
- Depends on is now ENG-238 alone. Scope needs its headroom and names test_load_budget.py. ENG-228, ENG-225, ENG-233, ENG-236 and ENG-237 were listed only because they also edit manage.md or docs/guide.md (the hubFiles misread, issue #322), so I dropped them. ENG-234 is integrated and was dropped too.
- Scope's size line says manage.md must end at or under `MANAGE_LIMIT` and that this ticket never edits the limit. No byte-offset workaround rule remains.
- The size criterion is tagged (respec 1, respec 2) and states the same rule.
- Added `## Re-spec 2`.

Lint: no errors. Two review-only warnings stand because the criteria are on prose no test can run. The sibling-overlap warnings for ENG-225, ENG-228, ENG-233, ENG-236 and ENG-237 stand deliberately. They come from the hubFiles misread (#322), and the owner said to keep only dependencies the Scope needs.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-239-babysit-step1-stop-route.md
risk: standard
questions: 0
