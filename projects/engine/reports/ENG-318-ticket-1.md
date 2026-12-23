# ENG-318 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-318-refresh-milestone-prs-behind-base.md

Summary: Bug, component scripts, Milestone none, Priority medium, Risk standard, about 30 lines of business logic. It makes `scripts/refresh.py` `graph_row` accept a row of any milestone. A milestone PR that has an open PR above it stays skipped, so `update-branch` never gives a stack bottom a new head and strands the PRs above it. "Has a PR above it" means another non-retired graph row with a `pr` lists this row's id in `dependsOn`. That read needs no new gh call, so the existing gh stub in `test_merge.py` is unaffected. The ticket also covers the `merge.py` header `refresh` paragraph, which says standalone only, and `tests/acceptance/test_merge.py`, whose "milestone row" case pins the skip.

Root cause: `graph_row` skips any milestone row. Separately, `reconcile.py` step 0.5 selects `behind` rebases only for `in_review` rows reading DIRTY or BEHIND. A milestone PR that is behind but not conflicting, or `awaiting_merge`, gets no refresh. When its checks fail on the stale base, its `checks-failed` decline is never retried at a fresh head. I did not reproduce the 7 stale M7 PRs from logs, so which of these paths each one took is unconfirmed.

Out of scope, stated in the ticket: stacks (the Rebases path), widening `behind` to `awaiting_merge` or to PRs that read CLEAN or BLOCKED while behind, and `rebases.py`. The narrow scope needs no design decision, so this is not NEEDS_DESIGN. The BACKLOG `(milestone)` item about the stack rule stays open for the full design.

Diagrams: none (the single-line "no diagram required" sentence).
Open questions: none.

Overlap: lint's first run raised `sibling-overlap` warnings against ENG-279, ENG-281, ENG-283 to ENG-288, ENG-292, ENG-302 to ENG-304, ENG-309 and ENG-316. All came from my Scope naming `commands/manage.md` and `references/manage/prs.md` only to say they need no change. I removed those names and the lint is now clean, with no errors or warnings. No open ticket touches `scripts/refresh.py`, `scripts/merge.py` or `test_merge.py`.

The spec self-check (items 1 to 15, 17) was not run, since this is a standard-risk ticket and spec-gate covers it. No scratch checkout was made.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-318-refresh-milestone-prs-behind-base.md
risk: standard
questions: 0
