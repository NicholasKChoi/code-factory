ENG-203 re-spec 1: criterion 3 and Context now use `util.py` / `./util.py` instead of bare `x` / `./x`. The criterion is tagged (respec 1), and a Re-spec 1 section is appended. No branch work is affected.

ticket-lint --graph --spec exits 0 with 3 warnings:
- sibling-overlap with ENG-200 on `scripts/ticket-lint.py`: unchanged by this re-spec and not addressed here. The manager should decide whether to add Depends on.
- review-only on the docstring criterion: the docstring is prose, so the review-checked form is allowed.
- open-question: not addressed here.

verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-203-lint-sibling-overlap-path-matching.md
risk: unchanged
questions: 0
