# ENG-239 ticket report 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-239-babysit-step1-stop-route.md

Summary: Bug, component commands, Milestone none, Risk standard, about 8 lines, no dependencies. `commands/manage.md` Mode `babysit <PR>` routes only the five babysitter verdicts, so a step-1 stop report (PR not OPEN, no longer a draft, head moved) matches no route. The ticket adds a route that ends babysitting of that PR for this pass: no GREEN, no wait restart, no rework or merge, log the reason, continue up the stack. The change is prose only, so the criteria are scenario-based and no test asserts wording. `agents/babysitter.md` is untouched. Docs line: `docs/guide.md` and the manage.md section. No doc edit is needed.

Size trap: `commands/manage.md` is 175141 bytes against `MANAGE_LIMIT` 175146 in `tests/acceptance/test_load_budget.py`, so 5 bytes of headroom. Scope requires the new bullet to be offset by behavior-neutral tightening elsewhere in manage.md. A criterion has `test_load_budget.py` pass with its limit not raised.

Diagrams: none (single component).

Open questions: none.

Lint: no errors. One `review-only` warning stands. It is the prose-only scenario criterion, which the template allows. Many `sibling-overlap` warnings stand (ENG-225, 228, 233, 234, 236, 237, 238). They name `commands/manage.md` or `test_load_budget.py`. I set no Depends on, because the edits are in different sections of manage.md. The shared byte budget is the real coupling: whichever merges last must fit under the limit, so the manager may want to serialize these.

Type: launch Bug, written Bug, no change.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-239-babysit-step1-stop-route.md
risk: standard
questions: 0
