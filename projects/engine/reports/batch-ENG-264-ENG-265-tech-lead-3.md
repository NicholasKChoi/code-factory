# Tech-lead gate: batch ENG-264-ENG-265

## Decision

No blockers, no untested hotspots. Both branches pushed and opened as draft PRs. They are independent standalone PRs on `main` (no file overlap, no dependency).

### Opened PRs (bottom to top)

1. https://github.com/NicholasKChoi/code-factory/pull/351 - base `main` - new - head `9c451cb4618902d72862d859212feb205b526182` (ENG-264)

## Merge risk
**low** - test harness and CI checkout depth only: no product code, public surface, or critical path changes, a revert undoes it, and tests pin the new behavior.

## Review focus
No hotspots: the change is test infrastructure; a defect in it fails or skips tests visibly (and an `sh` skip fails under CI), and it touches no code that runs outside the test suite.

2. https://github.com/NicholasKChoi/code-factory/pull/352 - base `main` - new - head `fe67cc9ef71f1e663c45219f8eefc5f2d76f3bd5` (ENG-265)

## Merge risk
**medium** - adds a command-line surface (`plugin.py exec`, which the session hook runs for lock renew, status, and end) and changes how the bot, hook, and drive pass launch the lock and graph scripts; backward-compatible while every `.sh` exists, and a revert undoes it.

## Review focus
- [`scripts/plugin.py:41-50`](https://github.com/NicholasKChoi/code-factory/pull/352/files#diff-4ff2de43b847e93cb129afac81296b73e0d55406d2aac6db639fe97a98083b2d) - every Python caller routes through `script_cmd`; a precedence or caching mistake would run a stale `.sh` beside a new `.py`, or fail every caller once a `.sh` is deleted - check the `.py` is looked up under `RENAMES` and the `.sh` under the raw name, and nothing is cached - pinned by [`tests/acceptance/test_plugin.py`: test_each_file_set_resolves_to_its_argv, test_the_answer_follows_the_files_at_each_call](https://github.com/NicholasKChoi/code-factory/pull/352/files#diff-7985fe5942d1f49872209d9a1b4e955ae15a87fd51e7f9aed858c6a7d2ee98c5R47-R96)
- [`scripts/plugin.py:57-66`](https://github.com/NicholasKChoi/code-factory/pull/352/files#diff-4ff2de43b847e93cb129afac81296b73e0d55406d2aac6db639fe97a98083b2d) - the hook's lock renew runs through `exec` and swallows failures, so a broken `exec` would let the session's lease lapse silently and another manager take the project - check the callee replaces the process (same pid, its exit code) and a missing script exits non-zero - pinned by [`tests/acceptance/test_plugin.py`: test_exec_runs_the_file_present_at_each_run_in_place_of_itself](https://github.com/NicholasKChoi/code-factory/pull/352/files#diff-7985fe5942d1f49872209d9a1b4e955ae15a87fd51e7f9aed858c6a7d2ee98c5R115-R127)
- [`scripts/run-pass.py:242-249`](https://github.com/NicholasKChoi/code-factory/pull/352/files#diff-aff3d7233bfe32e409a6b326423d24136ebc2bc5baf6de6c7315f0b6e98821c6R242-R249) - the drive pass takes, renews, and releases its lock and writes the graph through `Driver.script`; a failure reported under the wrong name or swallowed would hide why a pass stopped - check a failed callee is named `<name>.sh exit <N>` whichever file ran - pinned by [`tests/acceptance/test_run_pass.py`: test_a_failed_py_callee_is_named_by_its_sh_name](https://github.com/NicholasKChoi/code-factory/pull/352/files#diff-13d8bec31d13007a927fb086337f8ef5ec886c4f55bd46e93c2b3476e6be3a06R992-R1002)

Bodies for both PRs were set with `pr.sh body` (`body #351 rewritten`, `body #352 rewritten`). Titles were set by `pr.sh create`. No ticket names a `GitHub issue #<n>`, so neither body has a Fixes/Refs line.

## What I reviewed

- Scratch `tech-lead-ENG-264-ENG-265`, base `origin/main` = `42dbe684f8ce2fb9f6349991b82937d2ef2b260c` for both.
- ENG-264 `origin/main...eng-264-model-checker` (8 commits): 8 files, +997/-4. Reviewable +421/-3 (`tests/acceptance/modelcheck.py`, `tests/acceptance/fixture.py`, `.github/workflows/ci.yml`), plus +79 toy fixtures under `tests/acceptance/models/`, and the rest tests.
- ENG-265 `origin/main...eng-265-script-resolver` (2 commits): 28 files, +881/-127. Reviewable +260/-97 (`scripts/plugin.py`, 15 Python callers, `scripts/retro-gather.sh`, `bot/run.py`, `hooks/register.ts`), and the rest tests.
- Checks: INVARIANTS.md (Merging stays gated, No owner answer is lost, Plugin paths stay portable, State upgrades are never skipped), PROJECT.md Open questions (none), design/M7.md (no Safety and contracts section), criticalPaths (none touched: lock.sh, migrate-state.sh, bot/sync.py and the checkout.sh symbols are only called, not changed).
- Verified at the ENG-265 tip: no `"bash"` script argv left in `scripts/*.py` or `bot/*.py`. No `.sh` literal left in hook argv's. Only `next` and `design-ahead` have both forms at the base, and their `.sh` is a pure `exec python3` wrapper. No `run-command.py` exists. No module name is shared between `scripts/` and `bot/`, so putting `scripts/` ahead of `bot/` on `sys.path` in `control.py` and `drive-end.py` shadows nothing. Every remaining `script("...")` in gate/rebases/babysit/open-pr names a `.py`-only file.

## Non-blocking notes

- `hooks/register.ts`: no test runs the hook. The wiring is a fixed argv (`python3 <root>/scripts/plugin.py exec <name>` plus the old arguments and timeouts), which I read against each old line, and the interpreter choice behind it is pinned in `test_plugin.py`. The hook swallows lock-renew failures (unchanged from the base), so the Preview checks on #352 ask for a live lease-heartbeat check.
- `scripts/retro-gather.sh` embedded `collect_pr_comments`: `plugin.script_cmd` raising `FileNotFoundError` is not caught there. No production producer exists: `pr-comments.sh` exists at the base, and no port deletes it in this PR.
- `scripts/open-pr.py` `Ctx.printed` copies `plugin.printed` instead of calling it (gate.py and babysit.py use the shared one). This is a small duplicate, not a defect.
- The design's hook line (`fs.existsSync` per call) describes the mechanism re-spec 2 rejected. The ticket says the designer should update it.
- ENG-264's `ModelCase` reads `plugin.RENAMES` when `scripts/plugin.py` exists. With #352 merged first or second, that only adds the `run` -> `run-command` rename, and no `run-command.py` exists. The PRs merge in either order.

## Verdict
verdict: OPENED
pr: ENG-264 351 9c451cb4618902d72862d859212feb205b526182 new
pr: ENG-265 352 fe67cc9ef71f1e663c45219f8eefc5f2d76f3bd5 new
