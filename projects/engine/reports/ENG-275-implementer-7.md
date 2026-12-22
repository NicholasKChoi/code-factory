# ENG-275 implementer report 7: Port ci-wait.sh to ci-wait.py (rework 1)

- Ticket: ENG-275. Branch: `eng-275-port-ci-wait`, base `origin/main` (f04bd5d). Tip: `2612b763026868a08aa2b4d0520a9f00f010090e`.
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-275-port-ci-wait`. `checkout.sh task` reused it at 347c08f. The checkout has no `origin/eng-275-port-ci-wait` ref, so the own-commit check was skipped (common.md Skips).
- Commits on top of 347c08f: fd8e8e6 (the fix, the model rows, and the new test), c749942 (the new test waits 0.5 s before its alive precondition, so a break can fail that precondition), 2612b76 (the new test is renamed to what it asserts).
- Both Rework 1 Required-fixes boxes are ticked in the ticket.

## Fixes

1. `scripts/ci-wait.py` `Run.gh`: a gh exit of 124 is now the bound only when `--bound` was given (`if self.bound is not None and code == BOUND_REACHED:`). New model states `idle-watch-exits-124` and `ci-json-exits-124` have the four rows the review specified, word for word. All 8 generated tests pass on `sh` and `py`.
2. `scripts/ci-wait.py` `Run.gh`: I took the review's first option. Under `--bound`, gh runs as `timeout <left> gh ...`, as at the base, through a plain `subprocess.run`. The Python-side wait, the own-session start, and the SIGTERM/SIGKILL escalation are gone, so `signal` is no longer imported. `timeout` keeps the deadline in its own process group, so gh still ends at the bound after ci-wait.py is killed. Without a bound, gh runs plain, as at the base. When the command can't be started, the message names `cmd[0]` (`timeout` or `gh`).
   - New `HangingGhTest.test_no_gh_outlives_the_bound_after_the_run_is_killed`:
     - It starts the run with `--bound 2` and a hanging watch, in its own session.
     - It reads gh's pid from the `pids` file, waits 0.5 s, and asserts gh is alive.
     - It then sends `os.killpg` SIGTERM to the run and asserts gh is gone (a zombie counts as gone) within 4 s of the start.
     - Cleanups SIGKILL the gh pid and the run's group, ignoring `ProcessLookupError`, then `proc.wait(timeout=5)`.
     - This test fails under the old implementation (break `py-bound` below).

## Files touched

- `scripts/ci-wait.py`: `Run.gh` as above; the `signal` import is dropped.
- `tests/acceptance/models/ci-wait.json`: 2 states, added to `initial` and `states`, and 4 transitions.
- `tests/acceptance/test_ci_wait_model.py`: 2 `SCENARIOS` entries.
- `tests/acceptance/test_ci_wait.py`: imports `signal` and `subprocess`; new helpers `alive` and `kill_quietly`; the new `HangingGhTest` case.
- Ticket: Rework 1 boxes ticked.

## Tests run

- At fd8e8e6, `python3 scripts/test-parallel.py`: 119/119 modules passed.
- After c749942 and 2612b76, which change only `test_ci_wait.py`, `python3 -m unittest test_ci_wait`: 14 tests OK. `HangingGhTest` at the tip: OK.
- At fd8e8e6, `test_ci_wait` plus `test_ci_wait_model`: 121 tests OK, including `test_{sh,py}_{idle_watch,ci_json}_exits_124{,_unbounded}`.
- Invariants encoded:
  - With no `--bound`, a gh exit of 124 is a pass-through (watch) or is ignored (`--json` read), as at the base.
  - Under a bound, no gh outlives the bound, even when the run's group is killed.
- I added or edited no acceptance spec file beyond these repo unittest modules. `commands.acceptance` is the same unittest suite; I ran the touched modules alone and the full set through test-parallel.

## Pre-existing tests edited

None in this pass. `HangingGhTest` gained one new case; the other cases are unchanged.

## Doc claims

- `scripts/ci-wait.py` `Run.gh` docstring: "Runs gh and returns its exit code; ends the run at the bound." This is true because `at_bound` is called when `left <= 0` or when the exit is 124 under a bound.
- Same docstring: "Under a bound gh runs inside `timeout`, which holds the deadline in its own process group, so gh still ends at the bound when this process is killed first." The code side is `cmd = ["timeout", str(left), *cmd]`. That GNU `timeout` makes itself a process group leader is coreutils behavior. `test_no_gh_outlives_the_bound_after_the_run_is_killed` passes under it and fails under the own-session alternative (`py-bound`).
- `test_ci_wait.py` `alive` docstring: "Whether `pid` runs; a zombie counts as gone." The body returns False on state `Z` or when there is no `/proc` entry.

## Pinned outputs

None.

## Mutation checks

The table was built from: `at 2612b763026868a08aa2b4d0520a9f00f010090e 3bdde19334a4f147`.

- **Where they ran:** in the `mutate-ENG-275` scratch: a checkout of the branch at c749942, then a fresh one at 2612b76 to re-run the `test_ci_wait.py:254` rows after the rename. The rename changed no line numbers. Each break was reset with `git checkout -- <file>` and `git diff --exit-code` before the next. The runner was `/tmp/claude/implementer-ENG-275/mut.py` with `breaks.py`.
- **Provisioning:** none. The tests are stdlib only and `codegen` is empty.
- **tree-record.py on the task checkout:**
  - Before the first scratch: empty listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`.
  - Before the second scratch: the same.
  - After the last remove: empty listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`. The records match.
- **Carried rows:** `test_babysit.py` and `test_checks_evidence.py` are unchanged since 347c08f, so their rows are carried from report 5.
- **Rejected alternatives**, each written as a working implementation:
  - The Python-held bound with gh in its own session (the 347c08f code).
  - A fixed `.py` or `.sh` path to `required-checks`.
  - A gh 124 counted as the bound whatever `--bound` says (the 347c08f behavior).
  - A single-name `sed`.
- **Breaks that survived** (no table row; each is an accepted alternative):
  - `py-bound` on `test_bound_ends_a_hung_gh_and_leaves_no_child`: it is the other working bound.
  - `no-deadline` on the killed-run test (timeout dropped, so gh stays in ci-wait's group and the group kill ends it): this is the review's other accepted fix. Because of it, the name claims only "no gh outlives the bound", not that the bound is what ends gh.

| item | break (file:line, change) | alternative | failing line |
|------|---------------------------|-------------|--------------|
| tests/acceptance/test_babysit.py:99 | `plugin.py` printed word forced to `bash` | | tests/acceptance/test_babysit.py:99 |
| tests/acceptance/test_babysit.py:126 | same break | | tests/acceptance/test_babysit.py:126 |
| tests/acceptance/test_checks_evidence.py:314 | `checks-evidence.sh` call back to `bash "$scripts/ci-wait.sh"` | | tests/acceptance/test_checks_evidence.py:320 |
| claim tests/acceptance/test_checks_evidence.py:314 the py runs | `checks-evidence.sh` call back to `bash "$scripts/ci-wait.sh"` | old call | tests/acceptance/test_checks_evidence.py:320 |
| claim tests/acceptance/test_checks_evidence.py:314 both names of its bound line name the absent checks | `sed` accepts only `ci-wait.py:` (then only `ci-wait.sh:`) | single-name parser | tests/acceptance/test_checks_evidence.py:321 |
| tests/acceptance/test_checks_evidence.py:316 | `sed` accepts only `.py` (fails the `.sh` row); only `.sh` (fails the `.py` row) | | tests/acceptance/test_checks_evidence.py:321 |
| tests/acceptance/test_checks_evidence.py:320 | `exit "$code"` becomes `exit 1` | | tests/acceptance/test_checks_evidence.py:320 |
| tests/acceptance/test_checks_evidence.py:321 | `sed` accepts only one name | | tests/acceptance/test_checks_evidence.py:321 |
| tests/acceptance/test_checks_evidence.py:323 | `exit "$code"` becomes `exit 1` | | tests/acceptance/test_checks_evidence.py:325 |
| claim tests/acceptance/test_checks_evidence.py:323 a failing stub | `exit "$code"` becomes `exit 1` | | tests/acceptance/test_checks_evidence.py:325 |
| claim tests/acceptance/test_checks_evidence.py:323 is named by its py name | text `(ci-wait.py exited` becomes `(ci-wait.sh exited` | | tests/acceptance/test_checks_evidence.py:326 |
| tests/acceptance/test_checks_evidence.py:325 | `exit "$code"` becomes `exit 1` | | tests/acceptance/test_checks_evidence.py:325 |
| tests/acceptance/test_checks_evidence.py:326 | `(ci-wait.sh exited` | | tests/acceptance/test_checks_evidence.py:326 |
| tests/acceptance/test_ci_wait.py:207 | scripts/ci-wait.py:80 `plugin.script_cmd(...)` becomes a fixed `required-checks.py` path | | tests/acceptance/test_ci_wait.py:213 |
| claim tests/acceptance/test_ci_wait.py:207 the names come from required-checks (through the resolver) | scripts/ci-wait.py:80 fixed `.py` path (fails the sh row); fixed `bash .../required-checks.sh` (fails the py row) | fixed-extension lookup | tests/acceptance/test_ci_wait.py:213 |
| claim tests/acceptance/test_ci_wait.py:207 one call | scripts/ci-wait.py:80 runs `required-checks` once more before the real call | | tests/acceptance/test_ci_wait.py:215 |
| claim tests/acceptance/test_ci_wait.py:207 with the factory dir | scripts/ci-wait.py:80 passes `factory + "/"` | | tests/acceptance/test_ci_wait.py:215 |
| tests/acceptance/test_ci_wait.py:209 | fixed `.py` path fails the `sh` row; fixed `.sh` path fails the `py` row | | tests/acceptance/test_ci_wait.py:213 |
| tests/acceptance/test_ci_wait.py:214 | scripts/ci-wait.py:87 appends an extra name `zz` | | tests/acceptance/test_ci_wait.py:214 |
| tests/acceptance/test_ci_wait.py:217 | scripts/ci-wait.py:84 `if done.returncode != 0:` becomes `if False:` | | tests/acceptance/test_ci_wait.py:223 |
| claim tests/acceptance/test_ci_wait.py:217 exit 5 of required-checks exits 5 | same break | | tests/acceptance/test_ci_wait.py:223 |
| claim tests/acceptance/test_ci_wait.py:217 before any gh call | scripts/ci-wait.py `main` runs the watch before `required_names` | | tests/acceptance/test_ci_wait.py:225 |
| tests/acceptance/test_ci_wait.py:219 | fixed `.py` path fails the `sh` row; fixed `.sh` path fails the `py` row | | tests/acceptance/test_ci_wait.py:224 |
| tests/acceptance/test_ci_wait.py:223 | `if done.returncode != 0:` becomes `if False:` | | tests/acceptance/test_ci_wait.py:223 |
| tests/acceptance/test_ci_wait.py:225 | watch run before `required_names` | | tests/acceptance/test_ci_wait.py:225 |
| tests/acceptance/test_ci_wait.py:227 | scripts/ci-wait.py:81 `except OSError` returns `[]` instead of exiting 5 | | tests/acceptance/test_ci_wait.py:231 |
| claim tests/acceptance/test_ci_wait.py:227 no required-checks script exits 5 | same break | | tests/acceptance/test_ci_wait.py:231 |
| claim tests/acceptance/test_ci_wait.py:227 before any gh call | watch run before `required_names` | | tests/acceptance/test_ci_wait.py:232 |
| tests/acceptance/test_ci_wait.py:236 | scripts/ci-wait.py:118 `str(left)` becomes `str(left * 3)` | | tests/acceptance/test_ci_wait.py:247 |
| claim tests/acceptance/test_ci_wait.py:236 bound ends a hung gh | same break | | tests/acceptance/test_ci_wait.py:247 |
| claim tests/acceptance/test_ci_wait.py:236 leaves no child | scripts/ci-wait.py:118 gh started through `sh -c 'setsid "$@" >/dev/null & wait'` under the timeout | | tests/acceptance/test_ci_wait.py:251 |
| tests/acceptance/test_ci_wait.py:239 | the setsid break only when `"--watch" in args` (fails the watch row only); only when `"--json" in args` (fails the json row only) | | tests/acceptance/test_ci_wait.py:251 |
| tests/acceptance/test_ci_wait.py:246 | scripts/ci-wait.py:106 `sys.exit(BOUND_REACHED)` becomes `sys.exit(125)` | | tests/acceptance/test_ci_wait.py:246 |
| tests/acceptance/test_ci_wait.py:247 | `str(left * 3)` | | tests/acceptance/test_ci_wait.py:247 |
| tests/acceptance/test_ci_wait.py:248 | scripts/ci-wait.py:102 `required checks absent or pending: ` becomes `required checks absent: ` | | tests/acceptance/test_ci_wait.py:248 |
| tests/acceptance/test_ci_wait.py:251 | the setsid break (all phases) | | tests/acceptance/test_ci_wait.py:251 |
| tests/acceptance/test_ci_wait.py:254 | scripts/ci-wait.py:118-122 timeout wrap removed; gh started with `start_new_session` and the bound held by `proc.wait(timeout=...)` then `killpg` | Python-held bound, gh in its own session (347c08f) | tests/acceptance/test_ci_wait.py:276 |
| claim tests/acceptance/test_ci_wait.py:254 no gh outlives the bound | same break | Python-held bound | tests/acceptance/test_ci_wait.py:276 |
| claim tests/acceptance/test_ci_wait.py:254 after the run is killed | same break (gh survives only because the run was killed first; the bounded-run test passes under it) | Python-held bound | tests/acceptance/test_ci_wait.py:276 |
| tests/acceptance/test_ci_wait.py:272 | scripts/ci-wait.py:118 `str(left)` becomes `"0.3"` (gh ends early) | | tests/acceptance/test_ci_wait.py:272 |
| tests/acceptance/test_ci_wait.py:276 | the Python-held-bound break | | tests/acceptance/test_ci_wait.py:276 |
| tests/acceptance/test_ci_wait.py:278 | scripts/ci-wait.py:101 `if self.names:` becomes `if True:` | | tests/acceptance/test_ci_wait.py:283 |
| claim tests/acceptance/test_ci_wait.py:278 with no required names says checks still pending | same break | | tests/acceptance/test_ci_wait.py:283 |
| tests/acceptance/test_ci_wait.py:282 | `sys.exit(BOUND_REACHED)` becomes `sys.exit(125)` | | tests/acceptance/test_ci_wait.py:282 |
| tests/acceptance/test_ci_wait.py:283 | `if self.names:` becomes `if True:` | | tests/acceptance/test_ci_wait.py:283 |
| tests/acceptance/test_ci_wait.py:334 | scripts/ci-wait.py:43 `USAGE` names `ci-wait.sh` | | tests/acceptance/test_ci_wait.py:334 |
| tests/acceptance/test_ci_wait_model.py:130 | an empty `scripts/ci-wait.sh` created in the scratch | | tests/acceptance/test_ci_wait_model.py:131 |
| claim tests/acceptance/test_ci_wait_model.py:130 the live ci-wait.sh is gone | same | | tests/acceptance/test_ci_wait_model.py:131 |
| tests/acceptance/test_ci_wait_model.py:131 | same | | tests/acceptance/test_ci_wait_model.py:131 |

The new model rows are generated tests, not items in the list. They were checked on the `py` impl:
- Break `124-always`: `if self.bound is not None and code == BOUND_REACHED:` becomes `if code == BOUND_REACHED:`, the rejected base-diverging behavior.
  - `test_py_idle_watch_exits_124_unbounded` failed: stderr expected 0 lines, got 1.
  - `test_py_ci_json_exits_124_unbounded` failed: exit 124 != 0.
- Break `124-never`: the check becomes `if False:`.
  - `test_py_idle_watch_exits_124` failed: stderr expected 1 line, got 0.
  - `test_py_ci_json_exits_124` failed: exit 0 != 124.

## Codegen, build, lint

- Codegen and build: not set.
- Lint, run piece by piece at fd8e8e6: `py_compile` on the changed files, `shellcheck -S warning scripts/*.sh migrations/*.sh`, `test_allow_coverage`, `test_load_budget`, `migration-check.sh`, and `json.tool` on the model. All clean.
  - The later commits touch only `test_ci_wait.py`, which passed `py_compile` at the tip.
  - No `.sh` changed, so `bash -n` has nothing new to check.
- `commands.unit` (`bot/tests`): not run; no `bot/` change.

## Invariant check

- Merging stays gated: upheld. `ci-wait.py` still runs only `gh pr checks` (now under `timeout`) and `required-checks`.

## Unverified assumptions added

None. The ticket already lists that `gh` ends on SIGTERM when `timeout` kills it, and the port now uses `timeout` exactly as the base did. The fake gh (a Python sleep) stands in for it.

## Behavior notes

- When gh ignores SIGTERM, there is no longer a SIGKILL 5 s after the bound. The base's `timeout` had no `-k`, and the review flagged the escalation as beyond the base.

## Defects fixed in code this ticket adds or changes

- `scripts/ci-wait.py` `Run.gh`: a gh exit of 124 with no bound was taken as the bound. Covered by the model rows `idle-watch-exits-124-unbounded` and `ci-json-exits-124-unbounded`.
- `scripts/ci-wait.py` `Run.gh`: gh was orphaned with no deadline when the run was killed. Covered by `test_no_gh_outlives_the_bound_after_the_run_is_killed`.

## Out-of-scope findings

None.

## Verdict
verdict: needs_review
tip: 2612b763026868a08aa2b4d0520a9f00f010090e
