# ENG-315 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-315-drive-cost-no-reports-dir.md

Summary: Bug, scripts, risk low, about 10 LOC, no dependencies. Cause: `scripts/drive-cost.py` `read_logs` maps every `os.listdir(reports)` failure to exit 1, so a missing `reports/` dir fails the retro's cost source. Fix: only a missing dir (FileNotFoundError) gives the zero report with exit 0. Other listing failures (reports is a file) and unreadable window logs still exit 1. The header Exits paragraph is updated. The existing test `test_unlistable_reports_exits_1` pinned the old behavior for its "reports missing" subcase, so that subcase gets the new expected value. Criteria cover the regression test (fails at the base) and the file-instead-of-dir case, which stops a blanket swallow of listing errors.

retro-gather.py (ENG-306) is not on origin/main (branch eng-306-port-retro-gather, tested). Only retro-gather.sh calls drive-cost.py, and it needs no change.

Diagrams: none (single-component).
Open questions: none.
Docs: none. The Docs line proposes a docs item (below).

Lint: clean for errors. One `sibling-overlap` warning stands, with ENG-306. ENG-306 names `scripts/drive-cost.py` only as the script retro-gather calls and does not edit it, so the two can run in parallel.

## Proposed docs item

Title: Document drive-cost.py exit codes in the retro guide. Code: `scripts/drive-cost.py` `read_logs` and `run`. Claim to add: a project with no `reports/` dir gets the zero report (exit 0), other listing or read failures exit 1, and bad arguments exit 2.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-315-drive-cost-no-reports-dir.md
risk: low
questions: 0
