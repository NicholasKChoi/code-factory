# ENG-115 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-115-board-cli-oserror-one-line.md

Bug, component bot, Milestone none, Priority low, Risk low, about 6 lines. No dependencies, On merge none.
`bot/board.py:main` catches only KeyError and ValueError, so `locked`/`state_dir` raising OSError gives a traceback on add/set/answer/delete. Scope adds an OSError handler in `main` (one stderr line naming the path, exit 1). `locked` keeps raising, with no fallback and no unlocked write. Criteria cover:
- the four write commands: one line, no Traceback, exit 1, board unchanged, no stdout;
- read commands sharing the handler;
- existing outputs unchanged.

Regression test goes in `bot/tests/test_board.py` via the subprocess `run_cli` helper with `XDG_STATE_HOME` under a regular file.

Diagrams: none (single-component, no diagram required). Open questions: none. Overlap: none. `scripts/control.py` already catches OSError, so it needs no change.

Low-ticket spec check items 1-15 were not run item by item. Only ticket-lint ran, and it printed no errors or warnings. No scratch checkout was made.
