# ENG-234 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-234-merge-retry-milestone-prs.md

Summary: Bug, component scripts, Milestone none, risk high (changes the `next.py` pick rules, a core control loop, and Merging stays gated), ~30 business-logic lines plus prose and test edits, Depends on none. Cause: `scripts/next.py` `read_graph` selects merge candidates only with `r[mi] == "none"`, and manage.md's open-PR pass says milestone rows are never candidates (its step 4 also says no PR stacks on the merged PR). Both tests (`test_next.py` "milestone row" non-firing case, `test_next_property.py` model) encode the defect. Fix: any milestone's `in_review` or `awaiting_merge` row with a numeric PR is a candidate, plain and lean. Criteria cover unconsidered, retryable, final-same-head, lean, bad pr cell, property model, docs, and the manage.md byte budget (`MANAGE_LIMIT`; about 600 bytes of headroom, so edits must replace text).

Diagram: one (read/act/record flowchart; the pick rules are a control loop).

Open questions: none.

Observations:
- The `milestone record` rule still precedes `merge`, so while a live milestone record exists the stranded PRs are not retried. Left out of scope; the incident drive had no live record.
- Reconcile 0.5 Behind PRs stays `milestone=none` (later sibling).

Lint: no errors. Warnings standing:
- `sibling-overlap` with ENG-224, 225, 226, 227, 228, 233 on `commands/manage.md`, `docs/guide.md`, `README.md`, `scripts/next.sh`, `scripts/run-pass.py`, `scripts/drive-loop.sh`, and `tests/acceptance/test_load_budget.py`. The manage.md and guide.md overlaps are hubFiles (mechanical rebase conflicts). Those tickets are the ones this bug blocks, or doc and budget tickets over other sections. The README, next.sh, run-pass.py, and drive-loop.sh names are only a search-and-fix sweep, not planned edits. A Depends-on would deadlock ENG-224/226/227 (blocked on the stranded PRs).
- `review-only` on the docs criterion: it is on doc text, which the rules allow.

Scratch checkout: none made. Nothing started.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-234-merge-retry-milestone-prs.md
risk: high
questions: 0
