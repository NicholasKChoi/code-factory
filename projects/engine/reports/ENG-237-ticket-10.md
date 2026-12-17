# ENG-237 ticket report 10 (re-spec 3)

Folded the single [mechanical] gap. The Tests scope line now requires every ForkTest refusal case that runs for a `milestone=none` row to also run for a milestone row such as `M1`. The cases are: status `awaiting_merge`, merge state `CLEAN`, two graph rows, and an open PR stacked above. Only `no row` is skipped for the milestone run. No `milestone != "none"` skip may remain, and a simplify pass must not drop these milestone cases. Each case asserts exit 4, refs unchanged, and the same `base-mismatch <branch>:` cause as the `none` row. Criterion 2 is tagged (respec 3) and names the break the tests must catch: the status, merge-state, row-count, or stack check skipped for milestone rows only. I appended `## Re-spec 3 - 2026-12-17`. The existing branch work stands, and only the tests need extending.

Lint: no errors. Warnings that stand:
- Five sibling-overlap warnings, against ENG-226, ENG-227 and ENG-228. They are the same ones earlier re-specs accepted. I did not change Depends on.
- One review-only warning on criterion 4. That criterion covers prose and comments that no test can run.

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-237-rebase-conflicting-milestone-prs.md

## Verdict

verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-237-rebase-conflicting-milestone-prs.md
risk: high
questions: 0
