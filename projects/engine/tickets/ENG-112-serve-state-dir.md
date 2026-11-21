# ENG-112: Key serve.sh state in the per-user state dir, not TMPDIR

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: low
- **Risk**: low
- **Invariants**: Merging stays gated (its `scripts/**` path matches; the change adds no PR step)
- **Unverified assumptions**: a sandboxed session can create and write the per-user state dir `~/.local/state/code-factory` and signal a process group an unsandboxed session started (tests fake the split with two TMPDIR values in one process tree, not a real sandbox)
- **LOC estimate**: 6 (scripts/serve.sh state path, header comment; tests excluded)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item filed from the ENG-111 debugger report (reports/ENG-111-debugger-1.md)

## Context

`scripts/serve.sh` sets `state=${CODE_FACTORY_SERVE_DIR:-${TMPDIR:-/tmp}/code-factory-serve}`; the pid and log files for each port live there. A sandboxed session runs with `TMPDIR=/tmp/claude-1000` and an unsandboxed one with TMPDIR unset, so each reads a different `state` dir: `serve.sh status <port>` says `stopped` for a server the other side started, `stop <port>` finds no pid file and kills nothing, and a later `start` for that port fails with "port already in use by another process". Same class as the board lock fixed at 5b824ac (which moved `bot/board.py:locked` to `${XDG_STATE_HOME:-~/.local/state}/code-factory`); `scripts/lock.sh`, `scripts/drive-loop.sh` and `scripts/question-bot.sh` already use that dir.

### Cause

`scripts/serve.sh` derives `state` from `TMPDIR`, which differs between the sessions of one user.

### Evidence

Read from the code: the `state=` line above is the only place the dir is chosen, and `alive`, `stop`, `start` and `status` all read `$state/<port>.pid`. No existing test runs `serve.sh` (`tests/acceptance/` has only `test_allow_coverage.py`, which parses allow rules), which is why the split went unseen.

### Ruled out

Other TMPDIR-keyed state in `scripts/`: `git grep` for `TMPDIR` under `scripts/` at the base shows `serve.sh` as the only script that keeps cross-process state there (the implementer re-checks and reports any other hit).

## Scope

- `scripts/serve.sh`: default `state` to `${XDG_STATE_HOME:-$HOME/.local/state}/code-factory/serve` (the per-user dir the sibling scripts use; an empty `XDG_STATE_HOME` counts as unset), so it never depends on TMPDIR. `CODE_FACTORY_SERVE_DIR` keeps overriding it. `mkdir -p` of the dir stays; when it cannot be created the script exits non-zero with a message and does not fall back to another dir.
- `scripts/serve.sh` header comment: fix the `$STATE is ...` sentence that names `TMPDIR`.
- `CHANGELOG.md` `## Unreleased`: one entry.
- Tests: add `tests/acceptance/test_serve.py` on `tests/acceptance/fixture.py`, running `serve.sh` as a subprocess (see `tests/acceptance/test_lock.py` for the shape). It points `XDG_STATE_HOME` at the fixture's state dir and does not set `CODE_FACTORY_SERVE_DIR`, so it never touches the real state dir. Every server it starts is stopped before the test ends, on failure paths too.
- No existing test depends on `serve.sh`'s state location (searched `tests/` for `serve.sh` and `code-factory-serve`: only allow-rule parsing in `test_allow_coverage.py`).
- Docs: `references/common.md` Processes and `agents/review.md` describe the `start`/`stop`/`status` commands only, not the state dir, so they stay true. No doc names `code-factory-serve`.

**Out of scope:** migrating or stopping servers an older `serve.sh` started under `${TMPDIR:-/tmp}/code-factory-serve` (transient pid files; no migration). Any change to `run.sh`, `allow.sh`, or the commands' arguments.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] Regression test in `tests/acceptance/test_serve.py`: a server started by `serve.sh start` under one TMPDIR is reported `running` by `serve.sh status <port>` and stopped by `serve.sh stop <port>` when those run under a different TMPDIR, with the same `XDG_STATE_HOME`; after `stop` the port is free. It fails at the base (the second TMPDIR sees `stopped` and `stop` leaves the server running) and passes after the change.
- [ ] A test covers the default dir: with `XDG_STATE_HOME` unset or empty, the pid and log files land under `$HOME/.local/state/code-factory` (HOME pointed at a temp dir), and a test fails if the default is dropped or moves back under TMPDIR.
- [ ] `CODE_FACTORY_SERVE_DIR`, when set, still decides where the pid and log files go; a test fails if it is ignored.
- [ ] When the state dir cannot be created (a regular file where the dir should be), `serve.sh start` exits non-zero without starting a server and without writing under TMPDIR.
- [ ] The `serve.sh` header comment no longer says the state dir follows TMPDIR; doc wording only, scoped to that file.
- [ ] `bash -n` and `shellcheck -S warning` pass on `scripts/serve.sh`.
- [ ] No INVARIANTS.md regressions

## Open questions

none
