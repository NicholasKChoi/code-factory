# ENG-111 root cause: board and intake lock files in TMPDIR may differ between bot and sandboxed session (unconfirmed lost-answer race)

- **Status**: confirmed
- **Passes**: 1 of 6; board round trips 0 of 3
- **Debug branch**: none
- **Ticket**: tickets/ENG-111-board-lock-state-dir.md

<!-- The debug loop's state (pipelines/debug.md). The debugger reads this file at the start of
     every pass and rewrites it at the end; nothing about the bug lives anywhere else. Owner
     attachments the bot saved are cited by path (reports/attachments/...). Never paste a secret,
     token, cookie, or user record here or into a diagnostic log line. -->

## Symptom

bot/board.py locked() and bot/intake.py add keep lock files in tempfile.gettempdir(). If a sandboxed session's TMPDIR differs from the bot's, board and BACKLOG writes take different locks and an owner answer could be lost. Unconfirmed; no observed loss. Owner triaged it as debug (Q122).

## Evidence

- BACKLOG.md entry (now removed), filed from a follow-up; Q122 answer C.
- Code at origin/main 4557617: `bot/board.py:locked` opens
  `os.path.join(tempfile.gettempdir(), "code-factory-board-<sha1(realpath)[:16]>.lock")` and flocks it;
  `board.update` (every `add`, `set`, `answer`, `delete`) and `bot/intake.py:add` (BACKLOG.md) both
  go through it. So the lock path depends on the process's TMPDIR.
- Bot side: the running bot (`code-factory-bot.service`, MainPID 454) has no TMPDIR in
  `/proc/454/environ`, `PrivateTmp=no`; the unit question-bot.sh writes sets only PATH. Its
  gettempdir() is `/tmp`.
- Sandboxed-session side: 117 transcript hits of `TMPDIR=/tmp/claude-1000` under
  `~/.claude/projects/`; the directory `/tmp/claude-1000` exists. Both are on the same filesystem
  (no private /tmp mount), so the only difference is the directory name.
- Live split already on disk for the strategy-game-sim board (key 3156f8b1c7ebd928 =
  realpath of WOTR_Combat_Simulator/.claude/code-factory/projects/strategy-game-sim/QUESTIONS.md):
  `/tmp/claude-1000/code-factory-board-3156f8b1c7ebd928.lock` (22:00:24, a sandboxed session) and
  `/tmp/code-factory-board-3156f8b1c7ebd928.lock` (23:16:05, the bot or an unsandboxed session).
  Two writers of one board used two different locks the same evening.
- Failing test `bot/tests/test_lock_tmpdir.py` (copy kept at
  `reports/ENG-111-test_lock_tmpdir.py`; it lived in scratch debug-ENG-111, no branch): process A
  (TMPDIR=a) enters `board.update` and pauses after reading the board; process B (TMPDIR=b) runs
  `board.py answer Q1 Discord`. B returns at once (took its lock while A held A's), A then writes its
  stale copy: Q2's edit lands, Q1's answer is gone. FAIL. Control with the same TMPDIR for both: B
  blocks about 3 s until A releases, both edits land, OK.

## Hypotheses

1. (confirmed) The lock path follows TMPDIR, so the systemd bot (`/tmp`) and a sandboxed session
   (`/tmp/claude-1000`) never exclude each other; a read-modify-write by one overwrites the other's
   concurrent write. Explains: the lock-file split on disk, the test failure, and the absence of an
   observed loss (the window is milliseconds per write, so a loss needs a near-simultaneous answer
   and manager edit).

## Ruled out

- Sandbox mounts a private /tmp (so even equal names would not share) - mountinfo shows / and /tmp on
  the same ext4 device; `/tmp/claude-1000` is visible from an unsandboxed process.
- Bot sets TMPDIR itself - not in its environ, not in the unit file.

## Cause

`bot/board.py:locked` keys the lock file under `tempfile.gettempdir()`, which reads TMPDIR. The bot
service runs with TMPDIR unset (`/tmp`); Claude Code's sandbox sets `TMPDIR=/tmp/claude-1000`. Each
side flocks a different file, so `board.update` and `intake.add` give no mutual exclusion between the
bot and a sandboxed manager. When both read-modify-write the same QUESTIONS.md (or BACKLOG.md)
inside one window, the later `os.replace` drops the earlier write, which can be an owner answer.

## Why it escaped

`bot/tests/test_board.py:test_concurrent_answers_all_land` and `test_intake.py` test concurrency with
threads in one process, so every writer shares one TMPDIR; the assumption that all writers see one
temp dir was never under test. The docstring ("a lock beside the system temp dir") states the
assumption as a design fact.

## Fix direction

- Key the lock on something every writer sees identically, independent of TMPDIR: the per-user
  state dir `${XDG_STATE_HOME:-~/.local/state}/code-factory` that lock.sh, drive-loop.sh and
  `intake.state_dir()` already use (writable from sandboxed sessions, since lock.sh runs there), e.g.
  `board-<key>.lock`. A lock file beside the board would also work but sits in the git-tracked state
  dir (only `worktrees/` is gitignored) and would need an ignore entry.
- `intake.add` needs no separate change: it calls `board.locked`. Update the board.py docstring.
- Same class, lower stakes: `scripts/serve.sh` keeps its state under `${TMPDIR:-/tmp}/code-factory-serve`,
  so a sandboxed agent cannot see or stop a server an unsandboxed one started on a port. Worth a
  backlog item, not this fix.
- Test: add `bot/tests/test_lock_tmpdir.py` (two processes, different TMPDIR, one paused inside
  `update`, other runs `answer`; assert both edits land). It fails at 4557617 and must pass after.
  Set XDG_STATE_HOME to a temp dir in the test so it does not touch the real state dir.
- `bot/sync.py` is a critical path but is not touched; board.py is the change (review: high risk is
  still warranted because a defect here loses answers).

## Owner repro steps

None needed.

## Pass log

<!-- One line per pass, appended: `<n> <YYYY-MM-DD> <step taken> -> <result>`. -->
1 2026-11-18 read board.locked/intake.add at origin/main, bot env (/proc, unit), sandbox TMPDIR (transcripts, /tmp), wrote two-process unit test in scratch -> confirmed: split lock files on disk for one board; test loses the answer with different TMPDIRs, keeps it with the same
