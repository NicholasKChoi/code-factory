# ENG-246 re-spec report

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-246-state-py-shared-state-reader.md`

Changes (design change: `intake.py` renamed `backlog.py`):
- Scope and the allow-rule criterion now name `backlog.py`. The criterion also says no rule exists for `intake.py`.
- Added a Scope rule that no new M6 script name may equal a `bot/` module (today board, discord_transport, fake, intake, run, slash, sync), with the `bot/board.py` sys.path reason.
- Added criterion (respec 1): a test lists `bot/*.py` at run time and fails on a collision with any allow-rule script basename or `state.py`/`automerge.py`.
- Added `## Re-spec 1 - 2026-12-19`.
- Invariants now also names "No owner answer is lost", because lint matched the Scope path `bot/`. The ticket edits nothing under `bot/`.

Lint (`--graph --spec`): exit 0, only `sibling-overlap` warnings. The ENG-248 and ENG-249 overlaps stand. Both are prose-only pointer tickets (ENG-248 names `bot/board.py`, `driver-handoff.py`, and `test_allow_coverage.py` only as header sources or tests that must stay green). Neither edits code this ticket changes, so they can run in parallel.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-246-state-py-shared-state-reader.md
risk: standard
questions: 0
