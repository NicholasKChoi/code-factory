# ENG-114 review 4

Branch eng-114-run-state-dir-empty-xdg, tip 9a00048dd1d9ccc93e8eddf4566c9a8075e299d4, base origin/main. Full review (not delta mode). Type: Chore.

**Verdict: APPROVE**

## Blocking findings

None.

## Spec gaps

None.

## Acceptance criteria

- With `XDG_STATE_HOME` empty, run.py's state dir is the per-user default, same as `intake.state_dir()`; a test fails if the empty value is honored: **pass**. bot/run.py:36 now uses `os.environ.get("XDG_STATE_HOME") or "~/.local/state"`, the same rule as bot/board.py:278. `state_path` (run.py:77-78) and `start_drive` (run.py:83) read `STATE_DIR` at call time, so thread files and `drive-loop.log` follow it. bot/tests/test_run_state.py `[empty]` asserts the subprocess value and `intake.state_dir()` both equal `<home>/.local/state/code-factory`. I swapped in the base run.py and the `[empty]` subtest failed with `'code-factory' != '/tmp/.../home/.local/state/code-factory'`.
- Set gives `<value>/code-factory`, unset gives the per-user default, and a test covers each: **pass**. The `[set]` and `[unset]` rows assert this. The subprocess env leaves out the caller's `XDG_STATE_HOME` and sets `HOME` to a temp dir, so the unset row really is unset. The implementer's mutation record shows each row failing on a break: a hard-coded default fails `[set]`, and a renamed leaf fails all three rows.
- Pre-existing tests keep their assertions: **pass**. The diff touches only bot/run.py, CHANGELOG.md, and the new bot/tests/test_run_state.py. Full `commands.unit`: 112 tests OK, 37 skipped (discord.py is not installed locally; these skips were already there).
- No INVARIANTS.md regressions: **pass** (below).

Chore check: the set and unset cases resolve exactly as before, since `get(k, d)` and `get(k) or d` differ only on an empty string. No pre-existing assertion changed. The behavior change is limited to the empty-value case the ticket scopes.

## Invariants touched

- No owner answer is lost (bot/**): **holds**. The change moves no answer path. With an empty value, thread state now lands in the same per-user dir as the heartbeat, drive requests, and board locks, instead of a cwd-relative dir.
- The other invariants have Paths the diff does not touch.

spec-checklist: none of the Engine invariants items apply except the Discord answer-path item (bot/**). It holds for the reason above. Naming and scope are fine: no out-of-scope edits (shell scripts and board.py are untouched), and no invented constants.

## Doc claims

- CHANGELOG entry: "treats an empty `XDG_STATE_HOME` as unset, like `board.state_dir` and the shell scripts". This is true per board.py:278 and the scripts' `${XDG_STATE_HOME:-...}`. "Before, an empty value made the bot write its thread files and `drive-loop.log` into a relative `code-factory` dir in its working directory": true for the base `.get(k, default)` behavior, which the mutation run confirmed. "while the heartbeat, drive requests, and locks used the per-user dir": true, since intake.py:100-110 aliases `board.state_dir` and board locks use `board.state_dir`. LESSONS CHANGELOG rule: the entry matches the whole branch diff.
- run.py module docstring (line 11) is unchanged and still true.

## Lint

`commands.lint` passes (bash -n, py_compile, shellcheck -S warning) with no output.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this was skipped.

## UI inspection

Not run: there is no browser UI and `commands.preview` is empty.

## Non-blocking notes

- bot/tests/test_run_state.py:9: `BOT = os.path.join(os.path.dirname(__file__), "..")` is not made absolute, yet it is passed as `PYTHONPATH` to a subprocess that runs with `cwd=self.dir`. Under `unittest discover` and Python 3.9+ `__main__`, `__file__` is absolute, so this works. The sibling bot/tests/test_lock_tmpdir.py:11-12 wraps it in `os.path.abspath` for the same subprocess pattern, which is sturdier.
- The new test does not set `setUpModule = isolate` the way siblings do (test_board.py:15, test_discord.py:29). Every `intake.state_dir()` call runs under a patched `HOME`/`XDG_STATE_HOME`, so nothing reaches the real state dir. No change needed.
- The implementer's report says they ran a bare `git stash` (against common.md Checkouts). They popped it at once and the tip content matches the report.

## Coverage

Reviewed bot/run.py (diff plus the STATE_DIR readers at lines 77-83 and 163), bot/board.py state_dir, bot/intake.py aliases, bot/tests/test_run_state.py against siblings test_intake.py:128-142, test_lock_tmpdir.py, test_board.py, test_discord.py, and state_home.py, and CHANGELOG.md. REPO.md Review checklist: Every diff (no REPO.md, template, or state-format change; the CHANGELOG entry is present) and Bot (no handler, subprocess, or board-edit change). Hook, Scripts, and Engine prompts do not apply. I ran lint, the full unit suite, and one mutation check (base run.py). I ran no acceptance tests.
