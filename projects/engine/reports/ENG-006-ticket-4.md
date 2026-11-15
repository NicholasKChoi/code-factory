# ENG-006 ticket author report (Re-spec 3)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-006-rewrite-checkout-statements.md (lint clean, no open questions).

Folded in:
1. Q9 (A): Scope item 12 now covers `pipelines/discovery.md` step 1 (launch passes the manager's `PROJECT_DIR`) and `agents/discovery.md` (input list, `checkout.sh scratch/remove "$PROJECT_DIR" discovery-lint`); manage.md names table discovery row agrees. New criterion.
2. Scope item 16 and a `(respec 3)` criterion: `test_simplify_rebase_up_sequence_keeps_upper_commits` with two rows. I reproduced row 2 in a scratch repo: after `checkout.sh task` force-refetches `eng-1` into the `eng-2` checkout, `rev-parse eng-1` returns the new tip (no-op rebase), while `git merge-base eng-1 eng-2` returns the fork point in both rows. The ticket therefore changes the brief (Scope item 2, Simplify bullet, and its criterion) to use `git merge-base` as the old-tip source; the implementer confirms row 2 fails with `rev-parse`.
3. common.md exit-2 example for `remove` fixed in Scope item 1; manager's tech-lead batch name uses `<first id>-<last id>` (Scope item 2, criterion).

Also updated: LOC header, Out of scope (tests exception for item 16), the diff-file-list criterion (adds `tests/acceptance/test_checkout.py`), and `commands.acceptance` in the pass criterion. Re-spec 3 entry appended. Branch commits 73ac991 and 18c9748 stand.

Overlap: none new.
