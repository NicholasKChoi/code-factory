# Tech-lead gate: batch ENG-269-ENG-269

## Decision

No blockers, no untested hotspots. Pushed and opened the draft.

## Opened PRs (bottom to top)

- https://github.com/NicholasKChoi/code-factory/pull/379, base `main`, new, head 958dc13ba5019398ec7c692f33fa6c8d3c256ac6

### Merge risk
**medium** - edits a call line in `scripts/lock.sh`, a critical path, and replaces a script that prompts and scripts call; the change stays backward-compatible (same output and exit codes, Python callers resolve either form) and a revert undoes it.

### Review focus
No hotspots: this is a port that keeps behavior. The model test runs every config state (absent, empty, set, padded with spaces) and every path input (cwd, linked worktree, outside, missing) against the new script and checks exit, stdout, and stderr. `lock.sh` and `checkout.sh` already needed `python3` on `PATH` before this change.

## What I reviewed

- Commit range 5defc1a..958dc13 (one commit, base `origin/main` 5defc1a), 28 files, +215/-57. Reviewable non-test change +53/-37.
- Compared `code-repo.py` with the deleted `code-repo.sh` line by line:
  - an empty argument means cwd, as before;
  - `rstrip("\n")` matches `$(...)` newline stripping;
  - the empty-value fallback is the same;
  - config stderr is discarded and rev-parse stderr passes through;
  - git's 128 is returned;
  - `os.path.dirname` matches `dirname`.
- Checked the seven shell call lines, three prompt lines, `upgrade.md` allow list, `reconcile.py`, `run-pass.py` PORTED, and `drive-loop.sh` plugin_files.
- Python and hook callers go through `plugin.script_cmd`/`scriptCmd`. `allow.py` already emits the `code-repo` `.py` rule.
- Ran `test_code_repo*.py` (29 tests, OK). The model test pins the resolution logic.
- Invariants:
  - Merging stays gated: no new PR, ready, or merge path.
  - Plugin paths stay portable: prompt lines keep `${CLAUDE_PLUGIN_ROOT}`.
  - State upgrades are never skipped: only a comment changes in `init-state.sh`.
  - No owner answer is lost: there is no bot code change, and `lock.sh` already required `python3`.
- No open question was answered. The ticket's Source names no GitHub issue, so the body has no Fixes/Refs line.

## Non-blocking notes

- A drive loop already running from the old `drive-loop.sh` lists `code-repo.sh` in `plugin_files`, so it ends with `plugin-updated` once a pull deletes that file. This is the designed behavior.
- `code-repo.py` is mode 100644. Every caller runs it with `python3`, and a test asserts that.

## Verdict
verdict: OPENED
pr: ENG-269 379 958dc13ba5019398ec7c692f33fa6c8d3c256ac6 new
