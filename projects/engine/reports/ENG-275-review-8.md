# ENG-275 review 8: Port ci-wait.sh to ci-wait.py (rework 1)

- Branch `eng-275-port-ci-wait`, tip `2612b763026868a08aa2b4d0520a9f00f010090e`, base `origin/main` (f04bd5d). This is a re-review after rework 1. I bounced 347c08f in review 6, so I reviewed the delta `347c08f..2612b76` and the code it touches, re-checked every test file across the branch against the Bar, and re-ran the record check and lint over the full range.
- Scratch: `review-eng-275-port-ci-wait`. Probe: `/tmp/claude/review-ENG-275-8/orphan.py`. It runs the base `ci-wait.sh`, the branch `ci-wait.py`, and `ci-wait-fixed.py` (the direction below) with `--bound 3` and a watch gh that hangs for 30 s. It sends a signal at 1 s and checks gh's pid at 5 s.

## Blocking findings

1. `scripts/ci-wait.py:120` - lifecycle / contract - `subprocess.run` handles `KeyboardInterrupt` by sending SIGKILL to its child, here `timeout`. A SIGINT to ci-wait.py (Ctrl-C in a terminal, or a SIGINT to the run's group) therefore kills `timeout`, and gh is orphaned with no deadline. The new docstring at lines 111-112 says "gh still ends at the bound when this process is killed first", and the code contradicts it.

   Reproduced with `orphan.py`, gh's pid checked at 5 s with a 3 s bound:

   | signal sent at 1 s | base `.sh` | branch `.py` | `.py` with the fix |
   |---|---|---|---|
   | SIGTERM to the group | gh gone | gh gone | gh gone |
   | SIGINT to the pid | exits 124, gh gone | exits -2, **gh alive** | gh gone |
   | SIGINT to the group | exits 124, gh gone | exits -2, **gh alive** | gh gone |
   | SIGHUP to the pid | gh gone | gh gone | gh gone |

   Why it matters:
   - The doc sentence the diff adds is false for SIGINT, and the Bar always blocks on that.
   - Rework criterion 10 ("When ci-wait.py's process group is killed ... no gh process is left running past the bound") fails when SIGINT is the signal that kills the group.
   - The base holds in every row, and Scope 2 requires "no process left behind" and the bound's kill as at the base.

   Direction: start gh with `proc = subprocess.Popen(cmd, stdout=stdout, stderr=stderr)` inside the existing `try`/`except OSError`, then `code = proc.wait()` after it. Do not use a `with` block or `subprocess.run`. A `KeyboardInterrupt` then leaves `timeout` running, and `timeout` ends gh at the bound. The probe's `ci-wait-fixed.py` is exactly this change, and it passes every row above.

   Make `test_no_gh_outlives_the_bound_after_the_run_is_killed` a table over `signal.SIGTERM` and `signal.SIGINT`, one `subTest` per signal:
   - Remove the `pids` file before each row, as `test_bound_ends_a_hung_gh_and_leaves_no_child` does.
   - Give each row its own Popen, its own cleanups, and its own `start`.
   - Send each row's signal with `os.killpg(proc.pid, sig)`.

   The production change the SIGINT row fails on is `scripts/ci-wait.py:120` as it stands at the tip (`subprocess.run`). Before the signal the precondition holds (gh is alive at 0.5 s), so `alive(gh_pid)` is True. After it, at the 4 s check, `alive(gh_pid)` is True at the tip (the fake sleeps 600 s) and False with the fix.

   criterion: 10: When ci-wait.py's process group is killed by SIGTERM or SIGINT while gh hangs under --bound, no gh process is left running past the bound (a test records gh's pid, kills the run's group with each signal, and asserts the pid is gone within a small margin of the bound)

## Required fixes check (from review 6)

- Fix 1 (a gh exit of 124 is the bound only under `--bound`) **landed**:
  - `scripts/ci-wait.py:124` reads `if self.bound is not None and code == BOUND_REACHED:`.
  - The states `idle-watch-exits-124` (`("[]", {"watch": 124})`) and `ci-json-exits-124` (`("[ci]", {"json": [check("ci", "pass")], "json_code": 124})`) are in `test_ci_wait_model.py`.
  - Their four rows in `models/ci-wait.json` match review 6 word for word: exits 124/124/124/0, and stderr bound line / `[]` / bound line / `[]`.
  - Without a bound, the `--json` read's exit code is ignored, as at the base.
- Fix 2 (the bound outlives a kill of ci-wait.py) **landed in part**:
  - gh now runs as `timeout <left> gh ...` (`:118`), as at the base, and `signal`, the own-session start, and the escalation are gone.
  - The new test follows review 6's steps: its own session, a wait for the pid, the alive precondition, `killpg` with SIGTERM, gone within 4 s, and cleanups that ignore `ProcessLookupError`.
  - The SIGINT path still orphans gh (finding 1).

## Acceptance criteria

1. Model generates and passes on `sh` and `py`; exits and rows meet Scope 1; the missing-model check works. **pass**. Review 6 checked this. The delta adds 2 states and 4 rows that keep every rule (`{script}` patterns, exits within `exits`). The implementer reports the 8 generated tests passing on both impls.
2. `test_ci_wait.py` runs `ci-wait.py` with assertions unchanged except the name. **pass**. The delta only adds a test.
3. Names come only from a resolver-found `required-checks` subprocess. **pass**, unchanged since review 6.
4. When the bound is reached while gh hangs, the run exits 124 within a small margin, names the right names, and the gh pid is gone. **pass**. `test_ci_wait.py:236`, and the record row breaks `str(left)` (`:118`) and the setsid break.
5. `checks-evidence.sh` runs `ci-wait.py` and accepts both bound line forms. **pass**, unchanged.
6. `babysit.py` and the run-pass handoff name `ci-wait.py`. **pass**, unchanged.
7. The old `ci-wait.sh:` form is fed to the `sed`. **pass**, unchanged.
8. The docstring is the old header with the name changed. **pass**. The module docstring is unchanged since review 6.
9. With no `--bound`, a gh 124 is not the bound (rework 1). **pass**. Model rows `idle-watch-exits-124-unbounded` and `ci-json-exits-124-unbounded`. The record's `124-always` and `124-never` breaks fail the matching rows on `py`.
10. When the process group is killed while gh hangs under `--bound`, no gh is left past the bound (rework 1). **fail**. A SIGTERM kill passes (`test_ci_wait.py:254`, probe row 1). A SIGINT kill of the group leaves gh alive past the bound (finding 1).
11. No INVARIANTS.md regressions. **pass**.

## Invariants touched

- Merging stays gated (`scripts/**`): **holds**. `ci-wait.py` still runs only `gh pr checks` (now under `timeout`) and `required-checks`.
- No other invariant's paths are touched by the delta.

## Pre-existing test edits

- None in the delta. Across the branch, the test-file diff matches review 6's list, plus the new `HangingGhTest` case and the two model scenarios. No test was deleted or weakened.

## Mutation record

- I ran `mutation-items.sh check` over `origin/main` on the task checkout (at tip 2612b76) with `ENG-275-implementer-5.md` and `ENG-275-implementer-7.md`. It exited 0 and printed only the skip of `models/ci-wait.json`, which is not a test-file kind.
- No acceptance-test report exists for the ticket, so I passed no `--skip-hash`.
- Claim rows for `test_ci_wait.py:254`, read:
  - "no gh outlives the bound" and "after the run is killed" each fail at `:276`, the gone assertion, under the 347c08f Python-held bound.
  - `:272`, the alive precondition, fails under `"0.3"`.
- The name's "after the run is killed" holds only for SIGTERM. That is finding 1, not a missing row.
- The surviving `no-deadline` break is an accepted alternative, and the name was narrowed to match it.

## Bot reconciliation

There is no `reviewBot` block in REPO.md, so this section is skipped.

## Lint

`commands.lint` passed in the scratch with exit 0: bash -n, py_compile, shellcheck, test_allow_coverage (20 OK), test_load_budget (8 OK), and migration-check.

## Non-blocking notes

- `tests/acceptance/test_ci_wait.py:266-269`: the wait loop ends once the `pids` file exists. The fake gh opens that file with `"a"` before it writes, so a read in that window gets an empty file and `split()[0]` raises `IndexError`. The test errors loudly, so this is a flake risk, not a silent pass. Consider waiting until the file is non-empty.
- `scripts/ci-wait.py:122`: when `timeout` itself is missing, the port prints `ci-wait.py: timeout: ...` where bash prints `timeout: command not found`. Both exit 127, and coreutils is always present.
- After SIGINT, the base exits 124 at the bound, because bash defers the signal while its child runs. With the fix, the port exits -2 at once while gh still ends at the bound. Finding 1 asks only that gh not outlive the bound. Matching the exit code too would mean ignoring SIGINT while gh runs, which I do not require.

## Coverage

- Reviewed:
  - `scripts/ci-wait.py` in full, `Run.gh` line by line against the base `bounded_gh`
  - `tests/acceptance/test_ci_wait.py` (stub, helpers, `HangingGhTest`)
  - `test_ci_wait_model.py` scenarios
  - `models/ci-wait.json`, the delta rows
  - callers `run-pass.py:1093-1115` (no `--bound`, so no `timeout`), `checks-evidence.sh:63-76`, `babysit.py:201`
- REPO.md Review checklist: I applied Every diff and Scripts. Engine prompts, Bot, and Hook do not apply.
- UI inspection: not run. `commands.preview` is empty, and there is no browser UI.
- LSP: not available. Callers were found by grep.
- I ran no acceptance tests (review rule). The probe runs the scripts directly, not test files.

## Required fixes

- [ ] scripts/ci-wait.py:120 - Replace `subprocess.run(...)` with `proc = subprocess.Popen(cmd, stdout=stdout, stderr=stderr)` inside the `try`/`except OSError`, then `code = proc.wait()`, with no `with` block, so a KeyboardInterrupt does not SIGKILL `timeout` and gh still ends at the bound. Make `test_no_gh_outlives_the_bound_after_the_run_is_killed` a table over `signal.SIGTERM` and `signal.SIGINT`, one `subTest` each:
  - Before each row, remove the `pids` file.
  - Give each row its own Popen, cleanups, and `start`.
  - Kill the group with each row's signal.
  - Precondition: gh is alive at 0.5 s. At the 4 s check, the SIGINT row has gh alive at the current tip and gone with the fix.
  criterion: 10: When ci-wait.py's process group is killed by SIGTERM or SIGINT while gh hangs under --bound, no gh process is left running past the bound (a test records gh's pid, kills the run's group with each signal, and asserts the pid is gone within a small margin of the bound)

## Verdict
verdict: REQUEST_CHANGES
tip: 2612b763026868a08aa2b4d0520a9f00f010090e
text-only: no
