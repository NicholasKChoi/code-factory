# ENG-114: Treat an empty XDG_STATE_HOME as unset in the bot's thread state dir

- **Type**: Chore
- **Component**: bot
- **Milestone**: none
- **Priority**: low
- **Risk**: standard
- **Invariants**: No owner answer is lost (its `bot/**` path matches; the change moves no answer path, only where thread-state files resolve when `XDG_STATE_HOME` is empty)
- **Unverified assumptions**: none
- **LOC estimate**: 2 (bot/run.py STATE_DIR definition and the docstring line naming it; tests excluded)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item filed from the ENG-111 spec-gate report

## Context

`bot/board.py` `state_dir` (which `bot/intake.py` aliases as `state_dir`) uses `os.environ.get("XDG_STATE_HOME") or "~/.local/state"`, so an empty value counts as unset, matching the shell scripts' `${XDG_STATE_HOME:-...}`. `bot/run.py` `STATE_DIR` uses `os.environ.get("XDG_STATE_HOME", "~/.local/state")`, so an empty value yields the relative path `code-factory` and the bot writes its thread files and `drive-loop.log` into the current directory while the heartbeat, drive requests, and locks go to the per-user dir. No test sets an empty `XDG_STATE_HOME` for `run.py`, so the split was never exercised.

## Scope

- `bot/run.py`: make the `STATE_DIR` definition treat an empty `XDG_STATE_HOME` as unset, the same rule `board.state_dir` applies. Keep `STATE_DIR` a module attribute that `state_path` and `start_drive` read at call time (existing tests in `bot/tests/test_discord.py` replace `run.STATE_DIR` as an example). Do not change how `state_dir` in `board.py` behaves.
- `bot/run.py` module docstring: stays true for an empty value; adjust only if its statement about `$XDG_STATE_HOME` becomes inaccurate.
- Tests: add a case in the bot tests covering `run`'s state dir for a set, an empty, and an unset `XDG_STATE_HOME` (the import-time constant means the test re-evaluates it, for example by running the module's definition in a subprocess or reloading with a patched environment). The nearest existing shape is the set/empty/unset table in `bot/tests/test_intake.py`.
- No behavior change otherwise: set and unset values resolve as before.

**Out of scope:** the shell scripts (they already use `:-`); merging `run.STATE_DIR` into `board.state_dir`; any other bot path.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] With `XDG_STATE_HOME` empty, the state dir `run.py` uses for thread-state files and the drive-loop log is the per-user default under the home dir, the same directory `intake.state_dir()` returns for the same environment; a test fails if the empty value is honored (a relative `code-factory` path).
- [ ] With `XDG_STATE_HOME` set, `run.py` uses `<value>/code-factory`; with it unset, the per-user default; a test covers each, so the empty-value fix cannot change them.
- [ ] Pre-existing tests keep their assertions (a Chore changes no behavior the owner sees in the set and unset cases).
- [ ] No INVARIANTS.md regressions

## Open questions

none
