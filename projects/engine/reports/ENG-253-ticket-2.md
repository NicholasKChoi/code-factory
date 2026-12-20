# ENG-253 ticket report 2 (re-spec: rename to backlog.py)

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-253-backlog-py-match-tag-tally.md`. This replaces `ENG-253-intake-py-match-tag-tally.md`, which I deleted.

## Changes

- The script is `scripts/backlog.py`, and the test is `tests/acceptance/test_backlog.py`. Every `intake.py` and `test_intake` mention is renamed. Criteria that name the script carry `(respec 1)`.
- Dropped as collision-only:
  - the `bot/board.py` sys.path change;
  - the by-path loading of the bot's `intake` in tests;
  - the by-path load of the script in `next.py` and `run-pass.py` (they now import `backlog` normally);
  - the import-isolation criterion;
  - the "No owner answer is lost" invariant, since `bot/` is no longer touched. The board is read through its CLI via subprocess.
- Checked that no `backlog` module or file exists elsewhere in `scripts/`, `bot/`, or `tests/acceptance/`. No new collision.
- The rest of the ticket is unchanged: the match, tag, and tally contracts; the DQ5 and DQ6 settlements; the manage.md and pipeline edits; and the existing `next.py` and `run-pass.py` test rows keeping their assertions. A `## Re-spec 1` section was appended.

## Action for the manager

ENG-246's ticket still names `intake.py` in its `allow.sh` Scope and criterion. ENG-246 needs the same rename to `backlog.py`, or this ticket's `test_allow_coverage.py` criterion fails.

## Lint

`ticket-lint --graph --spec` exits 0. It printed only warnings, which I left standing:
- `scripts/backlog.py` is a new file.
- `FACTORY_DIR/projects/` is a state-dir path, not a code-repo path.
- Sibling-overlap warnings, unchanged from report 1 (a mechanical overlap with ENG-254 on `run-pass.py`, `manage.md` is a hub file, and the other files are mentions only).

## Verdict

verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-253-backlog-py-match-tag-tally.md
risk: standard
questions: 0
