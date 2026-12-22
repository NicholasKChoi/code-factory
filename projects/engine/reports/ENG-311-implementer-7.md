# ENG-311 implementer report 7 (Rework 1)

Ticket ENG-311, branch `eng-311-code-repo-fails`, tip `e69e4a6b09775aff62b39d105bdc72ec47407aec` (one new commit on ef3a335), checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-311-code-repo-fails`. No `origin/<branch>` ref existed, so no own-commit check applied; the checkout was not re-synced.

## Fixes done
- [x] `bot/tests/test_discord.py:743` - `RequestLoopTest.setUp` now creates `<self.dir>/state` and runs `git init -q` on it (setup only; no assertion changed). The request-loop tests' projects live at `<self.dir>/state/projects/<name>` (test_discord.py:807), so the real `lock.sh acquire` now finds a code repo.
- [x] Mutation claim rows added below.

## Files touched
- `bot/tests/test_discord.py`: two setup lines in `RequestLoopTest.setUp`.

## Pre-existing tests edited
- `bot/tests/test_discord.py:RequestLoopTest.setUp` (covers `test_a_request_waits_while_an_interactive_manager_holds_or_waits_for_the_lock`, `test_the_drive_resumes_once_the_interactive_holder_releases`, `test_a_waiting_leftover_survives_until_the_hold_ends`): setup only, Scope item 5 (fixture ran a caller outside any git repo).
- Grep of `bot/tests/` for other real-script callers: the other classes using `scripts_dir` (DriveHookTest, BootDriveTest, PluginCmdTest) call only the stubbed `drive-loop.sh`/`lock_sh("status", "/p")` stubs, and `lock()` (real `lock.sh`) is only used in RequestLoopTest. No other edit needed.

## Tests
- discord.py is not installable here (no pip, no python3-venv; installing needs the user: `sudo apt install python3-pip python3.12-venv`, then `pip install -r bot/requirements.txt`), so `RequestLoopTest` is skipped locally; `python3 -m unittest discover -s bot/tests`: 163 run, OK, 66 skipped (all discord classes). The fixture was checked by hand instead: in a fresh dir with `state/` git-initialized, `lock.sh acquire <dir>/state/projects/p retro` as an interactive holder prints `ACQUIRED`, rc 0. CI (which installs discord.py) is the run of record for the three tests.
- `python3 -m py_compile bot/tests/test_discord.py`: OK. No acceptance spec file added or edited this pass.

## Mutation checks
`mutation-items.sh` line: `at e69e4a6b09775aff62b39d105bdc72ec47407aec 3d7bcebead213d17`. The new edit adds no test, row, or assertion item; every item is in the unchanged `tests/acceptance/test_code_repo.py`, whose rows are in ENG-311-implementer-5.md (lines unchanged). Rework claim rows were run this pass in scratch `mutate-eng-311` (stdlib-only; no provisioning or codegen). `tree-record.sh` of the task checkout before and after: clean listing, hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, identical. Each break reset with `git checkout -- .` and `git diff --exit-code`.

| Item | Break | Failing line |
|---|---|---|
| claim tests/acceptance/test_code_repo.py:56 header exit line names the failing run's code | `scripts/code-repo.sh` header `# Exit 128:` changed to `# Exit 2:` | tests/acceptance/test_code_repo.py:59 |
| claim tests/acceptance/test_code_repo.py:61 config wins over the common-dir parent | `scripts/code-repo.sh` config lookup line replaced by `repo=` (common dir wins, the rejected alternative) | tests/acceptance/test_code_repo.py:65 |
| claim tests/acceptance/test_code_repo.py:67 main checkout prints the main checkout | `repo=$(dirname "$common")` replaced by `repo=$PWD` (main row prints the outside cwd) | tests/acceptance/test_code_repo.py:75 |
| claim tests/acceptance/test_code_repo.py:67 linked worktree prints the main checkout | `repo=$(dirname "$common")` replaced by `repo=$(git -C "$path" rev-parse --show-toplevel)` (only the linked row fails: worktree prints itself) | tests/acceptance/test_code_repo.py:75 |

## Codegen, build, lint
No codegen/build set. `py_compile` of the edited file OK; script unchanged this pass.

## Invariant check
Merging stays gated: upheld; test setup only.

## Out-of-scope findings
none new.

## Verdict
verdict: needs_review
tip: e69e4a6b09775aff62b39d105bdc72ec47407aec
