# ENG-275 review 6: Port ci-wait.sh to ci-wait.py

- Branch `eng-275-port-ci-wait`, tip `347c08fad093798f32aebdd300c9fd35033e86c8`, base `origin/main` (merge-base f04bd5d). Full review (first review of the ticket).
- Scratch: `review-eng-275-port-ci-wait`. Probes: `/tmp/claude/review-ENG-275/probe.sh` and `orphan.py`. They run the base `ci-wait.sh` (from `git show origin/main:scripts/ci-wait.sh`) and the branch `ci-wait.py` on the same fake `gh`.

## Blocking findings

1. `scripts/ci-wait.py:134` - contract - A `gh` that exits 124 counts as the bound even when no `--bound` was given. At the base, `bounded_gh` runs a plain `gh "$@"; return` with no bound, so 124 is not the bound there. In the watch, the base passes 124 through with no bound line. In the `--json` poll, the base ignores gh's exit code and parses the list. Reproduced with `probe.sh`, no `--bound`:
   - Watch exits 124, no required names: base exits 124 with empty stderr. The port prints `ci-wait.py: bound Nones reached; checks still pending` and exits 124.
   - `--json` read exits 124 and lists `ci` passing, required `[ci]`: base exits 0. The port prints `ci-wait.py: bound Nones reached; required checks absent or pending: ci` and exits 124.

   Why it matters: Scope 2 says "A `gh` that itself exits 124 counts as the bound, as at the base", and design/M7 Behavior rules say "A port never fixes behavior". `run-pass.py:1098` is a production caller that runs ci-wait with no `--bound`. No model row covers gh exiting 124, so the equivalence proof misses it.

   Direction: guard the check with the bound, `if self.bound is not None and code == BOUND_REACHED:`. Add model states and rows that fail at the current tip:
   - State `idle-watch-exits-124`: `("[]", {"watch": 124})`.
     - `unbounded`: exit 124, stderr `[]`. The current tip prints 1 stderr line; it must print 0.
     - `bounded`: exit 124, stderr `^{script}: bound 2s reached; checks still pending$`.
   - State `ci-json-exits-124`: `("[ci]", {"json": [check("ci", "pass")], "json_code": 124})`.
     - `unbounded`: exit 0, stderr `[]`. The current tip exits 124; it must exit 0.
     - `bounded`: exit 124, stderr `^{script}: bound 2s reached; required checks absent or pending: ci$`.

   The base `.sh` gives each of these results (probe).

2. `scripts/ci-wait.py:116` - lifecycle - Under `--bound`, `gh` starts in its own session (`start_new_session=left is not None`), and only ci-wait.py itself enforces the bound. When ci-wait.py is killed, gh is orphaned and runs with no deadline. At the base, `timeout` holds the deadline in its own process, so gh still dies at the bound after ci-wait.sh is killed. Reproduced with `orphan.py`: run with `--bound 3` and a hanging watch gh, SIGTERM the run's process group at 1 s, then check gh's pid at 5 s. The base reports gh gone; the port reports gh alive (the fake sleeps 30 s).

   Why it matters: `babysit.py:201` prints `wait background python3 .../ci-wait.py ... --bound 3600` for the manager to run as a background command. If that background task is killed or its session ends, `gh pr checks --watch` keeps polling GitHub with no ceiling. Scope 2 says "the bound's kill ... as at the base" and "no process left behind".

   Direction, either of:
   - Run gh under `timeout <left>` as the base does, so the deadline outlives ci-wait.py.
   - Keep gh in ci-wait.py's own process group (drop `start_new_session`, and at the bound signal `proc` itself: terminate, then kill after 5 s), so a kill of the run's group reaches gh.

   Add a case to `HangingGhTest` that fails at the current tip:
   - Start `ci-wait.py ... --bound 2` with `hang="watch"` through `Popen(..., start_new_session=True)`.
   - Wait, bounded, for the `pids` file. Assert the recorded gh pid is alive (the precondition).
   - Send `os.killpg(<ci-wait pid>, SIGTERM)`.
   - Assert the recorded gh pid is gone within 4 s of the start. Treat a zombie (`/proc/<pid>/stat` state `Z`) as gone.
   - Register an `addCleanup` that kills the ci-wait group and the gh pid, ignoring `ProcessLookupError` (CLAUDE.md teardown rule).

   At the current tip gh is still alive at 4 s (sleep 600). With either fix it is gone.

## Acceptance criteria

1. Model generates and passes on `sh` and `py`; `exits` and rows meet Scope 1; the modelcheck missing-model check passes with `.sh` gone and fails without the JSON. **pass** (by reading).
   - `origin.commit` f04bd5d is the base tip.
   - `exits` [0,1,2,5,8,124] each appear as a row's exit; 8 is the pass-through code.
   - Every required row group is present: usage, config 5, the idle watch pass/fail/no-checks, required pass/fail/cancel/skipping/pending/absent, a workflow match, duplicates, `--json` printing no list, and the bound in the watch and in the poll.
   - `{script}` is used on every self-naming line.
   - `missing_models` (`test_modelcheck.py:191`) lists `ci-wait` only when the `.sh` is gone and the JSON is absent.
   - I did not run the generated tests. The implementer reports a full-suite pass.
   - Gap: the model has no row for gh exiting 124 without a bound (finding 1).
2. `test_ci_wait.py` runs `ci-wait.py` with assertions unchanged except the name. **pass**. `RequiredChecksCallTest` was rewritten for criterion 3; its assertions are stronger: whole stderr, and the stub-call check is kept.
3. Names are read only from a resolver-found `required-checks` subprocess (`.py` and `.sh` stub; none gives exit 5 with no gh call). **pass**. Tests at `test_ci_wait.py:189-214`; the record includes the fixed-extension alternative.
4. Bound while gh hangs: exit 124 near the bound, names on stderr (or `checks still pending`), gh pid gone. **pass** for the cases the criterion names (`test_ci_wait.py:218-241`). Finding 2 is the related case the criterion does not name.
5. `checks-evidence.sh` runs `ci-wait.py`; old and new bound lines give the same output; a non-zero stub exit prints `ci-wait.py exited <code>`. **pass** (`test_checks_evidence.py:303-326`).
6. `babysit.py` prints `python3 .../ci-wait.py`; the run-pass handoff names `ci-wait.py`. **pass** (`test_babysit.py:99`, `test_plugin_callers.py:208`).
7. The old `ci-wait.sh:` form is fed to the `sed` and passes. **pass** (`test_checks_evidence.py:315` row `ci-wait.sh`).
8. The docstring is the old header with the name changed. **pass**: I diffed base header lines 2-23 (comment marks stripped, `ci-wait.sh`→`ci-wait.py`) against the docstring and they are identical. `required-checks.py` stays as at the base.
9. No INVARIANTS.md regressions. **pass**, see below.

## Invariants touched

- Merging stays gated (`scripts/**`): **holds**. `ci-wait.py` calls only `gh pr checks` and `required-checks`, and no diff line adds `gh pr create`, `ready`, or `merge`.
- Rules agree across agents: not touched. No prompt names `ci-wait`; I re-grepped the whole tree, and outside migrations the only hits are the model origin path, the modelcheck test, and the old-form test row.
- Plugin paths stay portable / State upgrades / No owner answer lost: no matching paths in the diff.

## Pre-existing test edits

Each edit falls under the ticket's rule for existing tests (the respec 1 rule: text printed by a changed script, or its old name, takes the new name) or is setup only:
- `test_babysit.py:99,126`
- `test_automerge.py`, 4 strings
- `test_required_checks_end_to_end.py`
- `test_plugin_callers.py:208`
- `test_run_pass.py`, the stub moved to `.py` (the `.py` is preferred over the `.sh` fallback, so the old stub was bypassed)
- `test_plugin_callers.py` `plugin_with`, setup only. The assertion is unchanged, and the sh form now really resolves the `.sh`.
- `test_checks_evidence.py` copy list, setup.

## Mutation record

- `mutation-items.sh check` over origin/main with `ENG-275-implementer-5.md` printed nothing besides the skip of `models/ci-wait.json` (not a test-file kind) and exited 0. The hash is current.
- I read each test item's claim rows (`test_checks_evidence.py:314,323`; `test_ci_wait.py:189,199,209,218,236`; `test_ci_wait_model.py:128`). Each claim has a row whose failing line is the assertion that checks it.
- Rows recorded before be6b7e0/4b1b4b6 ran against a `scripts_dir` that differed only in its temp-dir path and a deleted assertion, so they still match.
- The rejected alternatives (fixed-extension lookup, single-name `sed`, substring match) are written as working implementations.

## Bot reconciliation

There is no `reviewBot` block in REPO.md, so this section is skipped.

## Lint

`commands.lint` passed in the scratch with exit 0: bash -n, py_compile, shellcheck, test_allow_coverage, test_load_budget, and migration-check.

## Non-blocking notes

- `test_ci_wait.py` `HangingGhTest` (and the model's `*-hangs` states): if a kill regression ever lets the fake gh survive, its `time.sleep(600)` outlives the test, because no cleanup kills the recorded pid. Consider an `addCleanup` that kills each recorded pid and ignores `ProcessLookupError`.
- `scripts/ci-wait.py:152`: decoding with `"replace"` differs from the base heredoc's strict `open().read()` on non-UTF-8 output. Both exit 1, with different stderr. gh does not print such output, so this is not reachable.
- `scripts/ci-wait.py:74`: the line is about 125 characters, longer than its neighbours. Cosmetic.
- The SIGKILL after 5 s when gh ignores SIGTERM is beyond the base (`timeout` had no `-k`). The ticket's "no process left behind" endorses it.

## Coverage

- Reviewed:
  - `scripts/ci-wait.py` line by line against the base `ci-wait.sh`, including arg parsing, the exit map, stream order, the bound arithmetic, and signal codes
  - `scripts/checks-evidence.sh`, `merge.sh`, `run-pass.py`
  - `tests/acceptance/models/ci-wait.json`, `test_ci_wait_model.py`, `test_ci_wait.py`, `test_checks_evidence.py`, `test_plugin_callers.py`, `test_run_pass.py`, `test_babysit.py`, `test_automerge.py`, `test_required_checks_end_to_end.py`
  - `modelcheck.py` (stream matching, `missing_models`)
  - `plugin.script_cmd`
- Siblings compared: `scripts/merge-message.py:49-51` and `run-pass.py:128-148` (the plugin import pattern matches). `test_lock.py` is the exemplar for table layout.
- REPO.md Review checklist: I applied Every diff and Scripts (usage header vs parsing, no git or destructive steps, PATH use as at the base). Engine prompts, Bot, and Hook do not apply.
- UI inspection: not run (`commands.preview` is empty, and there is no browser UI).
- LSP: not available. Callers were found by grep: babysit.py, run-pass.py, checks-evidence.sh.
- I ran no acceptance tests (review rule). The model's generated tests were judged by reading plus the implementer's run.

## Required fixes

- [ ] scripts/ci-wait.py:134 - Count a gh exit of 124 as the bound only when `--bound` was given (`if self.bound is not None and code == BOUND_REACHED:`), as at the base. Add model states `idle-watch-exits-124` (`[]`, `{"watch": 124}`) and `ci-json-exits-124` (`[ci]`, `{"json": [check("ci", "pass")], "json_code": 124}`), each with these rows:
  - `idle-watch-exits-124`, `unbounded`: exit 124, stderr `[]`. Fails now: 1 line vs 0.
  - `idle-watch-exits-124`, `bounded`: exit 124, `^{script}: bound 2s reached; checks still pending$`.
  - `ci-json-exits-124`, `unbounded`: exit 0, stderr `[]`. Fails now: exit 124 vs 0.
  - `ci-json-exits-124`, `bounded`: exit 124, `^{script}: bound 2s reached; required checks absent or pending: ci$`.
  criterion: new: With no --bound, a gh that exits 124 is not the bound, as at the base: a watch exiting 124 with no required names exits 124 with no bound line on stderr, and a --json read exiting 124 that lists every required name passing exits 0; model rows for both pass on the sh and py impls
- [ ] scripts/ci-wait.py:116 - Make the bound outlive a kill of ci-wait.py, as the base's `timeout` did. Either run gh under `timeout <left>`, or keep gh in ci-wait.py's process group (no `start_new_session`; at the bound terminate `proc`, then kill it after 5 s). Add a `HangingGhTest` case:
  - Popen `ci-wait.py ... --bound 2` (`hang="watch"`) in its own session, wait for the `pids` file, and assert the gh pid is alive.
  - `os.killpg` the run with SIGTERM.
  - Assert the gh pid is gone (a zombie counts as gone) within 4 s of the start. It is alive at the current tip.
  - Register an `addCleanup` that kills the group and the pid, ignoring `ProcessLookupError`.
  criterion: new: When ci-wait.py's process group is killed while gh hangs under --bound, no gh process is left running past the bound (a test records gh's pid, kills the run's group, and asserts the pid is gone within a small margin of the bound)

## Verdict
verdict: REQUEST_CHANGES
tip: 347c08fad093798f32aebdd300c9fd35033e86c8
text-only: no
