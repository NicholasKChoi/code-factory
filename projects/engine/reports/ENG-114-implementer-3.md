# ENG-114 implementer report 3

Ticket ENG-114, branch eng-114-run-state-dir-empty-xdg, tip 9a00048dd1d9ccc93e8eddf4566c9a8075e299d4
Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-114-run-state-dir-empty-xdg
Status: needs_review

## Files
- bot/run.py:36: `STATE_DIR` uses `os.environ.get("XDG_STATE_HOME") or "~/.local/state"`. Docstring left as is (still true).
- bot/tests/test_run_state.py: new; set/empty/unset table. Runs `run` in a subprocess with a stubbed `discord` module (so it runs without discord.py) from a temp cwd, and compares `expanduser(run.STATE_DIR)` with the expected path and with `intake.state_dir()` under the same env.
- CHANGELOG.md: Unreleased entry.

## Tests
- New test: 1 test, 3 subtests, pass. Full `commands.unit`: 112 run, OK, 37 skipped (discord.py not installed locally; pre-existing skips). No pre-existing tests edited.
- Invariant: empty value resolves to the per-user default, same as intake.state_dir().

## Mutation checks (bot/run.py:36, each undone, file restored from copy)
- Revert to `.get("XDG_STATE_HOME", default)`: [empty] fails ('code-factory' != home/.local/state/code-factory).
- Hard-code `"~/.local/state"`: [set] fails.
- Rename `code-factory` to `cf`: [set], [empty], [unset] each fail.
- The intake.state_dir() assertions were not mutation-checked (production code outside scope).

## Doc claims
- CHANGELOG: "treats an empty `XDG_STATE_HOME` as unset, like `board.state_dir` and the shell scripts" is backed by bot/board.py:state_dir (`or`) and scripts' `:-`. "Before, ... relative `code-factory` dir" is the old `.get` behavior, shown by the first mutation's failure output.

## Build/lint
codegen/build unset. lint (bash -n, py_compile) ok; shellcheck was not run separately (only the first lint clauses ran via my invocation; no shell files changed).

## Notes
- I ran a bare `git stash` by mistake once; popped immediately, no work lost (checked status and run.py line 36).
- Unverified assumptions added: none. Out-of-scope findings: none.
