# ENG-115: Print one line, not a traceback, when board.py cannot use the state dir

- **Type**: Bug
- **Component**: bot
- **Milestone**: none
- **Priority**: low
- **Risk**: low
- **Invariants**: No owner answer is lost
- **Unverified assumptions**: none
- **LOC estimate**: 6 (bot/board.py `main` except clause; tests excluded)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item from review of ENG-111

## Context

After the lock moved to the per-user state dir, `bot/board.py:locked` (through `state_dir`) raises `OSError` when the dir cannot be created or the lock file cannot be opened (read-only HOME, a sandbox denial, a regular file where the dir should be). `bot/board.py:main` catches only `KeyError` and `ValueError`, so every CLI write command (`add`, `set`, `answer`, `delete`, all through `update`) ends in a Python traceback with exit 1. The failure is correct (the write must not run unlocked); the output is not usable by a person or a calling script. Existing tests cover the raise from `board.update`, not the CLI output, so the traceback went unseen. The other CLI commands (`list`, `get`, `free`) open the board file directly and can hit the same class of error on an unreadable file.

## Scope

- `bot/board.py:main`: add an `OSError` handler beside the `KeyError` and `ValueError` handlers. It prints one line to stderr that says what failed (the error's message includes the offending path) and returns 1. No traceback, same exit code as today.
- The handler only reports; `locked` and `update` keep raising, with no fallback dir and no unlocked write.
- `scripts/control.py` already catches `OSError` from `intake.add` and names the failing step; it needs no change.
- `CHANGELOG.md` `## Unreleased`: one entry.
- Tests: in `bot/tests/test_board.py`, a case in the CLI test class that runs `board.py` as a subprocess (the existing `run_cli` helper) with `XDG_STATE_HOME` under a regular file.

**Out of scope:** `bot/sync.py` and other in-process callers of `board.update` (they handle their own errors); any change to the lock path or to exit codes for other errors.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] With `XDG_STATE_HOME` under a regular file, each write command (`add`, `set`, `answer`, `delete`) run as a subprocess exits 1, prints exactly one non-empty line on stderr that names the path it could not use, and prints no `Traceback`. Fails at the base (traceback on stderr).
- [ ] In that case the board file is byte-for-byte unchanged and nothing is printed on stdout.
- [ ] The handler wraps the whole command dispatch, so a read command (`list`, `get`, `free`) whose board file cannot be opened also gets one line and exit 1; a test covers it if the implementer can make the open fail, otherwise the report says so.
- [ ] Existing `KeyError` (`no such item`) and `ValueError` outputs and exit codes are unchanged; existing tests keep their assertions.
- [ ] No INVARIANTS.md regressions

## Open questions

none
