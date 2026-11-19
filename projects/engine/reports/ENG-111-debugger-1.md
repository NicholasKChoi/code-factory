# ENG-111 debugger pass 1

## Step taken

1. Read `bot/board.py:locked`, `board.update`, and `bot/intake.py:add` at origin/main 4557617 (scratch debug-ENG-111).
2. Checked the bot's environment: `code-factory-bot.service` (PID 454) has no TMPDIR, `PrivateTmp=no`, and the unit sets only PATH. So it locks under `/tmp`.
3. Checked the sandbox's TMPDIR. Transcripts show `TMPDIR=/tmp/claude-1000` 117 times, and the directory exists on the same filesystem as `/tmp`.
4. Found both lock files on disk for one board, the strategy-game-sim QUESTIONS.md (key 3156f8b1c7ebd928):
   - `/tmp/claude-1000/code-factory-board-3156f8b1c7ebd928.lock` (22:00)
   - `/tmp/code-factory-board-3156f8b1c7ebd928.lock` (23:16)
5. Wrote the two-process unit test `bot/tests/test_lock_tmpdir.py` in the scratch and ran it.

## Result

- With different TMPDIRs the test fails. The answer process takes its lock while the other process holds its own lock, and the answer to Q1 is lost when the holder writes back its stale copy.
- Control run with the same TMPDIR passes. The answer blocks about 3 s, then both edits land.
- A copy of the test is at `reports/ENG-111-test_lock_tmpdir.py`. It is on no branch because the scratch is removed.

## RCA diff

- Status: investigating -> confirmed. Passes: 0 -> 1.
- Evidence: added the code path, the bot's environment, the sandbox TMPDIR, the two lock files for one board, and the test result.
- Hypotheses: H1 (TMPDIR-keyed lock gives no mutual exclusion) is now confirmed.
- Ruled out: a private /tmp mount, and TMPDIR set by the bot.
- Filled Cause, Why it escaped, and Fix direction. Added a Pass log line.

## Verdict

**CONFIRMED**

- **Cause:** `bot/board.py:locked` puts the lock under `tempfile.gettempdir()`. The bot runs with `/tmp`; sandboxed sessions run with `/tmp/claude-1000`. Each side flocks a different file, so `board.update` (every QUESTIONS.md write) and `intake.add` (BACKLOG.md) do not exclude each other. A concurrent read-modify-write then drops the other side's write, which can be an owner answer.
- **Why it escaped:** the concurrency tests use threads in one process, so every writer shares one TMPDIR.
- **Fix direction:** key the lock under `${XDG_STATE_HOME:-~/.local/state}/code-factory/` (the dir lock.sh, drive-loop.sh, and intake.state_dir already use), and fix the docstring. Add the test with XDG_STATE_HOME pointed at a temp dir; it must fail before the fix and pass after.
- **Failing test:** `bot/tests/test_lock_tmpdir.py`. Saved copy: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/reports/ENG-111-test_lock_tmpdir.py`. No branch.

## Out of scope

`scripts/serve.sh` keeps its server state under `${TMPDIR:-/tmp}/code-factory-serve`. Because of the same TMPDIR split, a sandboxed agent cannot see or stop a server an unsandboxed agent started. This is a backlog candidate.
