# ENG-249 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-249-manage-drive-next-checkouts-pointers.md

Title: Point manage.md's Drive, next, and Checkouts sections at their script headers. Component commands, Milestone M6, Type Chore (launch Type kept: prose-only, no visible behavior change), Risk standard, LOC 0 (about 8.6 KB cut from `commands/manage.md`), Depends on none, On merge none. Branch per manager: eng-249-manage-drive-next-checkouts-pointers (base origin/main c04359b).

Covers M6.6 (header pointers). Scope names four sections of `commands/manage.md`: Mode `drive` above the Open-PR pass, Fresh-session loop (vs `drive-loop.sh` header), Mode `next` step 2 rules (vs `next.py` docstring), Checkouts (vs `checkout.sh` header). Each lists what stays (scratch-name table, pick-to-stage table, Handoffs, `clean` call, legacy handoff, rules next.py does not decide) and the cut rules (rule stated once where acted on; another reader's only statement stays; headings kept because other files cite them). Criteria: byte shrink of at least 8,000 B with `test_load_budget.py` and `test_allow_coverage.py` green, full acceptance suite unchanged, review-read criteria for pointer form and kept rules, heading citations still resolve, no diff outside `commands/manage.md`. No wording test.

Diagrams: none (single-component, outside the core loop).
Open questions: none. Overlap: none with open tickets; section ownership follows the plan table (I1 and others untouched).

Lint: `ticket-lint.py --graph --spec` clean except three `review-only` warnings, which stand because the criteria are on prompt text no test can run. The first run flagged a missing `Plugin paths stay portable` invariant (added) and a `criticalPaths` warning for naming `scripts/checkout.sh` (now referred to as the `checkout.sh` header, so the warning is gone). Scope line 20 in Context still cites it as a header pointer only. No scratch checkout was made.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-249-manage-drive-next-checkouts-pointers.md
risk: standard
questions: 0
