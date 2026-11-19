# ENG-101 implementer 4 (rework 1)

Branch eng-101-control-py-status, tip 4e83188c1eef958a52150114e62cc30a33cc7469, checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-101-control-py-status. Pre-call tip 0f1d095; no origin/<branch> ref existed, so the own-commit check was skipped.

Files:
- scripts/control.py: header exit-1 line replaced verbatim with the required text.
- tests/acceptance/test_control.py: test_last_drive_uses_the_newest_log_by_name now `os.utime`s drive-20261118-1000.md to time 1000 and asserts the largest-mtime log is not that file.
- Ticket: both Required-fixes boxes ticked.

Tests: `python3 -m unittest discover -s tests/acceptance -p test_control.py` 33 pass; bot unit 91 OK (21 skipped, no discord.py); py_compile and bash -n pass. shellcheck not run.

Mutation: control.py last_drive_lines sorted by os.path.getmtime instead of name; test_last_drive_uses_the_newest_log_by_name failed on the Last drive assertion (got the 2026-11-18 09:00 log). Undone. The new assertNotEqual on by_mtime asserts the fixture precondition and no production break can fail it; it is the check the ticket required.

Doc claim: header line quoted in the ticket; true per control.py:135 OSError path (as cited by review).

Status: needs_review.
