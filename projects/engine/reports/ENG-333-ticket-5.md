# ENG-333 ticket report 5 (re-spec)

Ticket: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-333-drive-notices-digest.md`

Folded in the owner's ENG-333 answer. Acceptance criterion 1 (now tagged `(respec 2)`) is a rule per stop point:
- Stop at the write that drops the pending entry: the entry is still pending after the restart, the urgent path does not post the log (its file is not newer than `started`), and the restart's digest flush posts it once.
- Stop after the urgent post and before the record write: the pending file holds no entry for the log, and no digest posts it.

The first test still fails if the post comes before the drop is saved. I added a `## Re-spec 2` section. Scope is unchanged. Re-posting the urgent notice itself after the second stop is the accepted window already in Scope.

Lint: no errors. Two warnings remain.
- `sibling-overlap` with ENG-335 on `docs/guide.md`. This warning was there before this re-spec, and I did not change Depends on. ENG-333 edits the drive bullet and ENG-335 edits another part of the guide.
- `review-only` on the docs and docstrings criterion. That criterion is on text no test can run, so the review-checked form is allowed.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-333-drive-notices-digest.md
risk: high
questions: 0
