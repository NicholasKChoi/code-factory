# ENG-313 ticket report

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-313-merge-trailer-cr.md`

Summary: Bug, component scripts, Milestone none, Priority low, Risk standard, LOC about 6, Depends on none. Root cause: `scripts/merge.py` `check_run` tests only `\n` in the trailer, while `merge-message.py prepare` also rejects `\r`. A trailer with `\r` therefore reaches prepare, fails there, and prints `declined ... merge-failed: usage: ...` (exit 3) instead of exit 2. The same one-sided check sits in `check_decline` for `detail`, so the ticket fixes both. `check_qualify` already rejects both characters. The tests pin only the `\n` rows (`usage-trailer-newline` and `usage-detail-newline` in `tests/acceptance/models/merge.json`). Criteria: a `\r` trailer and a `\r` detail each exit 2 with no gh call and no file written, and each fails at the base. The existing `\n` rows keep their assertions.

Docs: the line names the `scripts/merge.py` module docstring, whose "line break" wording stays true. No other doc states a character rule.

Diagrams: none (single-component).

Open questions: none.

Overlap: lint warns `sibling-overlap` with ENG-278 on `scripts/merge.py`. ENG-278 edits only the docstring and comments that name `stale-body`, not `check_run` or `check_decline`, so the two can run in parallel. The tickets already agree on the other lint warnings I resolved. No Docs: none, so no proposed docs item. No scratch checkout was made.

Lint: it reported an Invariants error, which I fixed. The only warning left is the ENG-278 overlap above.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-313-merge-trailer-cr.md
risk: standard
questions: 0
