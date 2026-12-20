# ENG-256 ticket (6), Re-spec 3

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-256-manage-callers-call-merge-qualify-open.md

Folded in the spec-gate 5 gap [mechanical] and the revised M6 design: every after-merge call (Auto-merge exit 0 bullet, Open-PR pass step 4, any Batch step 5 or babysit On GREEN reconcile wording) is `reconcile.py run ... --skip-rebase-above <merged PR>`. Criterion 6 says the merged PR's `rebase-above` line does not print. The Contracts criterion cites ENG-257's `--skip-rebase-above` cases in test_reconcile.py. The Unverified assumptions line was updated, and a Re-spec 3 section was appended. Searched the ticket for other "ignored" wording: none left. Type, Risk, and the other Scope are unchanged.

Lint: no errors. Warnings are sibling-overlap on hub file `commands/manage.md` and test files (disjoint passages, stated in Scope) and the existing review-only warning on the same-decisions criterion (prose, review-checked).

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-256-manage-callers-call-merge-qualify-open.md
risk: high
questions: 0
