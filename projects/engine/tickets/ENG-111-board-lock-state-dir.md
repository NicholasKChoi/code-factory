# ENG-111: Key the board lock in the per-user state dir, not TMPDIR

- **Type**: Bug
- **Component**: bot
- **Milestone**: none
- **Priority**: high
- **Risk**: high
- **Invariants**: No owner answer is lost
- **Unverified assumptions**: `flock` on a file under the per-user state dir excludes across processes of one user, including a sandboxed session and the systemd bot, because they share the filesystem and the state dir path; a sandboxed session can create and write the per-user state dir `~/.local/state/code-factory` (tests only fake this with a temp `XDG_STATE_HOME`)
- **LOC estimate**: 15 (bot/board.py `locked` and its docstring; tests excluded)
- **Depends on**: none
- **On merge**: none
- **Source**: /home/choin/git/code-factory/.claude/code-factory/projects/engine/reports/ENG-111-rca.md

## Context

`bot/board.py:locked` puts its lock file under `tempfile.gettempdir()`, which follows TMPDIR. The bot service runs with TMPDIR unset (`/tmp`); a sandboxed session runs with `TMPDIR=/tmp/claude-1000`. Each side flocks a different file, so `board.update` (every QUESTIONS.md write) and `intake.add` (BACKLOG.md, which calls `board.locked`) do not exclude each other, and a concurrent read-modify-write can drop an owner answer.

### Cause (from the RCA)

`bot/board.py:locked` keys the lock file under `tempfile.gettempdir()`. The two writers see different temp dirs, so they take different locks on one board.

### Evidence

- Two lock files for one board exist on disk, one under `/tmp/claude-1000/` and one under `/tmp/`, written the same evening.
- A two-process test (TMPDIR differs per process) loses the answer: the answering process returns at once while the other holds its lock, then the other writes back a stale copy. With the same TMPDIR for both, the answerer blocks and both edits land. A copy is at `reports/ENG-111-test_lock_tmpdir.py`.

### Ruled out

- A private `/tmp` mount in the sandbox (both dirs are on one ext4 device).
- The bot setting TMPDIR itself (not in its environ or its unit).

Why the tests missed it: `bot/tests/test_board.py` and `bot/tests/test_intake.py` test concurrency with threads in one process, so every writer shares one TMPDIR.

## Scope

- `bot/board.py:locked`: place the lock file in the per-user state dir `${XDG_STATE_HOME:-~/.local/state}/code-factory` (the dir `bot/intake.py:state_dir`, the lock and drive-loop shell scripts use; an empty `XDG_STATE_HOME` counts as unset), creating it when missing, keyed by the realpath hash as today. The lock path must not depend on TMPDIR. `bot/intake.py` imports `board`, so `board` cannot import `intake` at module level; the implementer picks how to share the dir logic (for example moving the resolution into `board` and having `intake.state_dir` call it) without changing `intake.state_dir`'s behavior.
- `bot/board.py:locked` failure path (respec 1): when the state dir cannot be created or the lock file cannot be opened (read-only HOME, a sandbox denial, a regular file where the dir should be), `locked` raises and the caller's write does not happen. It never falls back to another dir (TMPDIR, `/tmp`) and never runs the body unlocked; an unlocked or split-lock write is how an answer is lost.
- Fix the `board.py` module docstring sentence that says the lock sits "beside the system temp dir".
- `intake.add` needs no change of its own (it calls `board.locked`).
- Tests: add `bot/tests/test_lock_tmpdir.py`, starting from `reports/ENG-111-test_lock_tmpdir.py` (two processes with different TMPDIR, one paused inside `board.update`, the other running `board.py answer`; both edits must land). It sets `XDG_STATE_HOME` to a temp dir for both processes so it never touches the real state dir. Every existing test that reaches `board.locked` (through `board.update`, `board.py` commands, or `intake.add`) points `XDG_STATE_HOME` at a temp dir too, so no test writes lock files into the real state dir. Examples: `bot/tests/test_board.py` concurrency tests, `bot/tests/test_intake.py`.
- (respec 2) One existing test changes its assertions: `tests/acceptance/test_control.py` `FileTest.test_unwritable_state_dir_exits_1_naming_the_step_after_filing`. It puts `XDG_STATE_HOME` under a regular file and asserts `control.py file` (with `driveOnAnswer: true`) still files the BACKLOG.md item and then fails at `create state dir for drive request`. `intake.add` takes `board.locked` in that same dir before `control.py:file_item` reaches `write_request`, so under the failure path above filing stops first (`control.py:file_item` reports `append to BACKLOG.md`) and nothing is filed; no `XDG_STATE_HOME` setup lets the lock succeed while the state dir then fails. Replace its assertions with: exit 1, stderr names `append to BACKLOG.md`, BACKLOG.md byte-for-byte unchanged, no traceback; rename the test to say filing fails without filing when the state dir is unusable. (respec 3) `control.py drive` fails at its `lock.sh status` step before `write_request`, so no command reaches `create state dir for drive request` when the state dir cannot be created.
- `CHANGELOG.md` `## Unreleased`: one entry for this change. (respec 3) Delete the existing Unreleased entry claiming `control.py` exits 1 naming `create state dir for drive request` when the per-user state dir cannot be created: it is untrue for `file` (filing now stops earlier at `append to BACKLOG.md`, which this change's own entry says) and for `drive` (`control.py drive` exits at its `lock.sh status` call before it reaches that step), so no command reaches that step in that case. Do not reword it.

**Out of scope:** `scripts/serve.sh` keeping its state under `${TMPDIR:-/tmp}/code-factory-serve` (same class; the manager files it to BACKLOG.md). Removing stale lock files left in `/tmp`. Any change to `bot/sync.py`. No migration: the per-user state dir is not the factory state dir and no REPO.md field or state file format changes.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] Regression test `bot/tests/test_lock_tmpdir.py`: with two processes whose TMPDIR differ, the process that runs `answer` waits while the other holds the board lock inside `update`, and after both finish the board holds both the answer and the other process's edit. It fails at the base (the answer is lost) and passes after the change.
- [ ] A lock taken under one TMPDIR is held against a process under another: a test fails if the lock path is derived from `tempfile.gettempdir()` or TMPDIR again (covered by the test above).
- [ ] With `XDG_STATE_HOME` unset or empty, the lock file lands under `~/.local/state/code-factory`; a test covers the unset and empty cases and fails if the default is dropped.
- [ ] A missing state dir is created by `locked`, and a lock file for a different board path gets a different file (two boards do not block each other).
- [ ] (respec 1) When the lock cannot be taken, the write does not happen: with `XDG_STATE_HOME` pointing at a path under a regular file (so the state dir cannot be created), `board.update` raises and the board file is byte-for-byte unchanged. The test fails if `locked` falls back to another dir or runs the body without a lock.
- [ ] `intake.state_dir` behaves as before (its existing test keeps its assertions), and `bot/intake.py` and `bot/board.py` still import without a cycle.
- [ ] The `board.py` docstring no longer says the lock is beside the system temp dir.
- [ ] (respec 2) Existing tests keep their assertions; only their `XDG_STATE_HOME` setup changes, and the implementer lists every test it edits. The one exception is the `control.py file` unwritable-state-dir acceptance test in Scope.
- [ ] (respec 2) With `XDG_STATE_HOME` under a regular file, `control.py file` exits 1, its stderr names `append to BACKLOG.md` with no traceback, and BACKLOG.md is byte-for-byte unchanged; the renamed acceptance test in `tests/acceptance/test_control.py` covers it and fails if filing falls back to another lock dir or appends unlocked.
- [x] (respec 3) No `CHANGELOG.md` Unreleased entry claims the `create state dir for drive request` step; doc wording only, no count.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-18

- Underspecified: what `locked` does when the state dir cannot be created or the lock file cannot be opened (a fallback to TMPDIR or an unlocked write would bring the race back), and the assumption that a sandboxed session can write the per-user state dir.
- Changed: Scope requires `locked` to raise with no fallback and no unlocked write; a criterion adds the test with `XDG_STATE_HOME` under a regular file (`board.update` raises, board unchanged); Unverified assumptions adds the sandbox-writable state dir.
- No branch work exists yet; nothing to keep or discard.

## Re-spec 2 - 2026-11-18

- Underspecified: the rule that existing tests keep their assertions ignored that `control.py file`'s unwritable-state-dir acceptance test asserts filing succeeds before the state dir fails, which the no-fallback lock in the same dir makes impossible; and the Unreleased CHANGELOG entry for that step.
- Changed: Scope and Acceptance carve that one test out, give its new behavior (exit 1, `append to BACKLOG.md`, BACKLOG.md unchanged, no traceback, renamed), and scope rewording the CHANGELOG entry to `drive` only.
- Branch `eng-111-board-lock-state-dir` at 0ad74ae stands as is; only the one acceptance test and the CHANGELOG entry remain.

## Re-spec 3 - 2026-11-18

- Underspecified: Re-spec 2's CHANGELOG reword (claim the step for `drive` only) would be false, because `control.py drive` exits at `lock.sh status` before `create state dir for drive request`.
- Changed: Scope and the CHANGELOG criterion now delete that Unreleased entry instead of rewording it; the criterion is that no Unreleased entry claims the step.
- Branch `eng-111-board-lock-state-dir` at 1eb1e5d stands, including the done acceptance test change; only the CHANGELOG entry deletion remains.

## Rework 1 - 2026-11-18 (review)

Review of b6f84b0 (reports/ENG-111-review-13.md) passed the lock fix and acceptance criteria; one blocking convention finding.

Findings:
- `bot/tests/test_board.py:15`, `bot/tests/test_intake.py:15`, `bot/tests/test_sync.py:16`, `bot/tests/test_discord.py:28`: the same five-line `setUpModule` (temp `XDG_STATE_HOME`) is copied four times and the copies have drifted in blank-line spacing.

Required fixes:
- [x] Add `bot/tests/state_home.py` with one function `isolate()` holding the five lines; in each of the four files import it (`from state_home import isolate  # noqa: E402`) and replace the function with `setUpModule = isolate`. No assertion changes; lint, unit, and acceptance suites stay green.

## Rework 2 - 2026-11-18 (review, text)

Review of 84475c0 (reports/ENG-111-review-15.md): Rework 1 landed; one blocking finding `(text)`.

Findings:
- `bot/tests/test_board.py:9`, `bot/tests/test_sync.py:8` (text): `from unittest import mock` is unused after `setUpModule` moved to `state_home.isolate`; main has neither line.

Required fixes:
- [ ] Delete the line `from unittest import mock` from `bot/tests/test_board.py` and `bot/tests/test_sync.py`; change nothing else. Unit suite stays green.
