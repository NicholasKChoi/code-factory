# ENG-245 ticket report 2

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-245-review-bar-traced-prose-defect.md

Chore, component agents, Milestone none, Risk standard, about 6 lines of prose in `agents/review.md` Bar, no dependencies. Scope: the paragraph after "A defect you reproduce" says a defect traced in a prompt line the diff adds or changes (quoted line, concrete input scenario, wrong reader behavior) counts as reproduced and blocks as `correctness`, keeping the production-reachable-input condition and the non-blocking "suspicion" route. Criteria: pre-existing tests and the two CLAUDE.md load-budget and allow-coverage tests pass, the text names the traced-prose case, the unreproducible-suspicion route stays, and no invariant regressions. No test asserts the wording.

- Searches: the reproduce rule is stated only in that Bar paragraph; the `agents/implementer.md` "could not reproduce" hit concerns build stages and stays true. No doc or test names it.
- Type: launch Chore, written Chore. Priority `normal` is not in the template's set, so I wrote `medium`.
- Diagrams: none required.
- Lint: errors fixed (Invariants now lists Rules agree across agents, Merging stays gated, Plugin paths stay portable). One `review-only` warning stands: the criterion is on prompt text no test can run.
- Open questions: none. Overlap: none.
- Note: `reports/ENG-245-ticket-1.md` (NEEDS_DESIGN about refresh.py milestone PRs) concerns a different subject than this item, so it looks misfiled under this id. I did not touch it.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-245-review-bar-traced-prose-defect.md
risk: standard
questions: 0
