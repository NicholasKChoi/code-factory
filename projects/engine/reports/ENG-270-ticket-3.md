# ENG-270 re-spec 1

Ticket: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-270-retire-wrappers.md`

Finding (spec-gate-2, `[mechanical]`): the `drive-end.py` `NOT_RUN` edit and the criterion that a test fails at the base for the `.py` form were wrong. I confirmed at `origin/main` that `NOT_RUN` already matches `next\.(?:sh|py)`.

Changes:
- Scope item 4 no longer edits `drive-end.py`. The grep for other readers of the three drive-loop log lines stays.
- Criterion 4 now only keeps the existing `.py` rows passing and the old-log `next.sh` fixtures classifying. It requires no new test.
- I removed the `NOT_RUN` pattern from the LOC estimate.
- I added the Re-spec 1 section.

Pattern search: no other site claims a drive-end edit or a base failure for the `.py` form.

Lint: no errors. The `sibling-overlap` warnings with ENG-267, 269, 271 and 282 stand. The rebase agent resolves hub-file conflicts, as the gate noted. A `code-search` warning on criterion 4 is fixed by rewording.

The gate's note on ENG-278 (stale-body port, shares `stale-body.sh` message text) is left for the manager. Adding ENG-270 to ENG-278's Depends-on would remove the question.

No diagrams. No open questions.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-270-retire-wrappers.md
risk: standard
questions: 0
