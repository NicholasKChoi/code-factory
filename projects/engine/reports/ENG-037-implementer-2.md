# ENG-037 implementer-2 (Rework 1, text-only)

- Branch eng-037-prose-only-regression-substitute, tip 8f353d737a6131c22c0bc5d96dccb352e9992b7e, checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-037-prose-only-regression-substitute
- agents/review.md Bug bullet: added "the criterion names a concrete input scenario and the behavior the corrected prose must produce for it, and the record is instead that scenario ...". Other elements kept.
- agents/implementer.md: the prose-only paragraph and the Bug ticket report line each now say review files a `test` finding for a missing record or base prose that already gives the right behavior; the paragraph also says to quote both prose passages in the report. The `git show`, no `regress-<id>`, and `needs_spec` text is kept.
- templates/ticket.md: removed one of the two blank lines before `## Open questions`.
- Tests: `python3 -m unittest discover -s tests/acceptance` passed, 257 tests OK. No code changed, so there are no mutation checks. I did not run codegen, build, or lint, since REPO.md commands were not applicable to text edits and I did not look them up.
- Out-of-scope findings: none.
- Status: needs_review
