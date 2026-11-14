# ENG-005 ticket report 3 (re-spec 2)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-005-migration-005-task-clones.md
Lint: `scripts/ticket-lint.py` exits 0 with no output.

## Summary

ENG-005 "Add migration 005 and checkout.sh convert (task worktrees become clones)", component scripts, ~200 business-logic lines (up from ~170 for the two new rows and the ordering), depends on ENG-003. I folded the designer's answer in design/M1.md into the ticket:
- `convert` judges each legacy worktree by the first matching row, in a fixed order: broken link, other repo, operation in progress, detached, branch differs from path, branch worktree.
- A worktree whose admin dir holds `rebase-merge`, `rebase-apply`, `MERGE_HEAD`, `CHERRY_PICK_HEAD`, or `REVERT_HEAD` is skipped.
- A worktree whose HEAD branch differs from its path, including a path that is not a valid branch name, is skipped.
- Both skips print the design's `cleanup:` line and touch nothing.
- `skipped` reasons are limited to the design's four.
- A skip does not change the exit code.
- Repeat runs print the skip lines again.
- The exit 5 message names both `/code-factory:upgrade` and the `checkout.sh convert` rerun.

The `respec 2` criteria cover:
- each new row, using the design's test-setup recipes (`legacy_worktree("eng-a")` then `git switch -c eng-b`; a detached worktree with a hand-made `rebase-merge` dir)
- the other markers as table rows
- judging order where two rows match
- skips leaving the exit code at 0, a rerun printing the same skip lines, and a rerun after the owner fixes the worktree converting it
- the exit 5 handoff after a skip

The open question is removed (Open questions: none). Earlier re-spec content and the Re-spec 1 section are kept, and a Re-spec 2 section is added.

## Diagrams

Both stay: the cross-component data flow is unchanged. In the convert path diagram, the read phase now shows the six-row classification order, a skip branch, and the detached removal.

## Open questions

none

## Overlap / manager action

- The exit 5 message belongs to ENG-003 (`task`, `fetch`, `remove`) and ENG-004 (`scratch`). Neither ticket says yet that the message must name the `bash '<checkout.sh>' convert '<FACTORY_DIR>'` rerun, as the design's exit-code 5 row now requires. ENG-003 is in `needs_spec`, so its re-spec should add this. As a fallback, ENG-005 Scope item 2 says that if the message at its base lacks the rerun, ENG-005 adds it in `scripts/checkout.sh`. Adding it in ENG-003/ENG-004 is cleaner.
