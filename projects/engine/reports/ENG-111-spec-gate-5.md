# ENG-111 spec gate (5)

Verdict: READY

ticket-lint: no errors, no warnings. Read at origin/main (fetched).

Both gaps from spec-gate-3 are closed:
- Item 16: Scope now requires `locked` to raise with no fallback and no unlocked write. A criterion has a test (`XDG_STATE_HOME` under a regular file, `board.update` raises, board unchanged).
- Item 15: the sandbox-writable state dir is in Unverified assumptions.

Checks:
- Grounded: `board.locked` (line 275, `tempfile.gettempdir()` at 278), the docstring sentence "beside the system temp dir", and `intake.state_dir` (line 100) match the ticket.
- Callers of `locked`: `board.update`, `intake.add` (intake.py:70), and `test_intake.py:89`. `sync.py` calls `board.update`. `test_sync.py`, `test_discord.py`, `test_board.py` and `test_intake.py` reach the lock. Scope covers them by rule ("every existing test that reaches `board.locked`"), not by a stale list.
- The failure case holds: `os.makedirs` under a regular file raises, so `update` fails before the read-modify-write. `load_cap` runs before the lock but only reads.
- Criteria are behavioral, with no code search criteria and no pinned counts. Risk high is right. Invariant named. Open questions none. Size is about 15 LOC.

Notes (non-blocking):
- The long-running bot keeps its `/tmp` lock until restarted, so tell the owner to restart it after merge.
- `bot/run.py:36` resolves an empty `XDG_STATE_HOME` differently from `intake.state_dir`. It is outside this ticket; consider filing it to BACKLOG.md.
- Keep the regression test's final assertion on file contents, not timing.
