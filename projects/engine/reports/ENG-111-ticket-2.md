# ENG-111 ticket report

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-111-board-lock-state-dir.md

Bug, component bot, Milestone none, Risk standard (as the manager set), about 15 LOC, no dependencies, On merge none. Moves the `bot/board.py:locked` lock file into `${XDG_STATE_HOME:-~/.local/state}/code-factory` (created when missing, empty XDG_STATE_HOME counts as unset). Criteria: the cross-process regression test `bot/tests/test_lock_tmpdir.py` (from the saved RCA test, fails at base), the XDG default and empty cases, state dir creation and per-board lock separation, `intake.state_dir` unchanged with no import cycle (intake imports board), docstring fix, and existing tests pointing XDG_STATE_HOME at a temp dir.

Diagrams: none (single-component).
Open questions: none.
Overlap with other tickets: none found.

ticket-lint: exit 0, no errors or warnings.

Notes for the manager:
- Risk: the profile's strongModelTriggers include "concurrency", and the RCA says high is still warranted. I kept `standard` as instructed, so spec-gate may want to raise it.
- Out of scope, to file in BACKLOG.md: `scripts/serve.sh` keeps its state under `${TMPDIR:-/tmp}/code-factory-serve`, the same TMPDIR split.
- No migration: the per-user state dir is not the factory state dir.
- I did not run the saved test against the base myself; the debugger recorded it failing there.
