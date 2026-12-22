# ENG-275: Port ci-wait.sh to ci-wait.py

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M7
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Merging stays gated (Paths include `scripts/**`; the script runs only `gh pr checks` and opens, un-drafts, and merges nothing)
- **Unverified assumptions**: `gh pr checks <pr> --repo <repo> --watch --fail-fast --interval <n>` blocks until the checks settle and prints a stderr line containing `no checks reported` for a head with none, and `gh pr checks --json name,workflow,bucket` prints a JSON list (or that same stderr line) even when it exits non-zero; both are what the tests' fake `gh` returns, and a real `gh` is not run; `gh` ends on SIGTERM when the bound kills it, as under the `timeout` command at the base
- **LOC estimate**: 130 (the new script: argument parsing and usage ~35, required-checks call and exit mapping ~15, bounded `gh` run with the bound's kill ~30, the heredoc's bucket check as the module's own function ~30, poll loop ~20; the call line and message edits in `checks-evidence.sh`; tests, model JSON, and docstring prose excluded)
- **Depends on**: ENG-264, ENG-266, ENG-268, ENG-274
- **On merge**: none
- **Source**: M7.1, M7.2, M7.6; `design/M7.md` Behavior rules "port of `<name>`" and "model checker ... `loop` kind script", Contracts "Script names in other scripts' output"; `plans/M7.md` row L and the port recipe

## Context

`scripts/ci-wait.sh` blocks until a PR's checks settle and, with `autoMerge.requiredChecks` set, until each required name passes; callers are `checks-evidence.sh`, `babysit.py` (a printed command), and `run-pass.py`. M7 ports it to Python behind a `loop`-kind state machine model, so the `.py` is proven equivalent to the `.sh` before the `.sh` is deleted. It uses the model checker (ENG-264), the resolver and its callers (ENG-265, through ENG-266 and ENG-268), and `required-checks` as ported by ENG-274, whose port already pointed `ci-wait.sh`'s call line at it.

## Scope

Pointers are to where to look; design/M7.md owns the contract names. Run order is the design's: model on the live `.sh`, then the `.py`, then callers, then delete the `.sh`.

1. **Model, on the live `.sh` first.** New `tests/acceptance/models/ci-wait.json` and `tests/acceptance/test_ci_wait_model.py` (`ModelCase`, `MODEL = "ci-wait"`), passing on the live `scripts/ci-wait.sh` before the `.py` exists. `script` is `ci-wait`, `kind` is `loop`, `origin.path` is `scripts/ci-wait.sh`, `origin.commit` is the PR's base tip (review checks it). The states, inputs, and rows are the implementer's, within these rules:
   - States are observable phases of the head's checks under the fake `gh` (the stub in `test_ci_wait.py` `CiWaitCase` is the example) and the factory's `requiredChecks` setting; inputs are a `gh` scenario plus argv, and each transition runs the script to its exit. A transition whose result depends on time (the bound) is an input that sets the interval and bound small, so it exits within `fixture.TIMEOUT`.
   - `exits` lists every exit the header documents: 0, 1, 2, 5, 124, and one pass-through code of the watch other than 0 and 1. Every one is the exit of at least one row.
   - Rows cover at least: usage errors (exit 2, no `gh` call); the config exit 5 (no `gh` call); no required names and the watch passing, failing, and reporting no checks; required names with a passing, failing, cancelled, skipped, pending, and absent entry, a name matched by `workflow`, and duplicate entries of one name; `gh --json` printing no list; and the bound reached during the watch and during the poll.
   - A `{script}` pattern is used for every line that names the script (`usage:` and the bound and failure lines), so both impls pass the same rows.
2. **`scripts/ci-wait.py`** (new, stdlib only, `#!/usr/bin/env python3`, run as `python3 <path>`). The module docstring is the old header with every `ci-wait.sh` changed to `ci-wait.py`; the names of other scripts in it stay as they read in the base (`required-checks`, already renamed by its port). Behavior, with every quirk kept (design: a port never fixes behavior):
   - Same arguments and defaults: two or three positionals, then `--factory` (required) and `--bound`, each at most once, in either order, with the first argument starting `--` ending the positionals; interval and bound are positive integers. Any malformed list exits 2 with `usage: ci-wait.py ...` on stderr before any `gh` or `required-checks` call.
   - The required names come from running `required-checks` for the factory dir through `plugin.script_cmd` (a subprocess, never an import). Any failure to get the list, including the script not being runnable, exits 5; its stderr passes through.
   - The watch, the poll's `--json` read, the bound's kill, the bucket rules (`fail`, `cancel`, `skipping` fail the run; absent or `pending` keeps polling; a name matches an entry's `name` or `workflow` whole), the stderr lines, the exit codes (0, 1, 5, 124, the watch's own code otherwise) and the order in which stdout and stderr are written are as at the base. The `gh` child is ended when the bound is reached, with no process left behind. A `gh` that itself exits 124 counts as the bound, as at the base.
   - Messages the script prints that name itself (`ci-wait.py: bound <n>s reached; ...`, `ci-wait.py: required check failed: ...`, `ci-wait.py: gh pr checks --json printed no list of checks`) use the `.py` name.
3. **Callers**, per the port recipe:
   - `scripts/checks-evidence.sh` (a not-yet-ported shell caller, whose port depends on this one): its call line becomes `python3 "$scripts/ci-wait.py" ...` with the same arguments and redirections; its header comments that name `ci-wait.sh` and its printed `(ci-wait.sh exited N)` text name the `.py`; the `sed` that reads the bound line out of ci-wait's stderr accepts both `ci-wait.sh:` and `ci-wait.py:` (owner answer on script names in output: every parser accepts both).
   - Python callers need no edit: `babysit.py` (printed command) and `run-pass.py` (the `Popen`) already resolve through `script_cmd`. Text in them that names the script changes to the `.py` name: `run-pass.py`'s docstring mentions, the `CI_WAIT_CONFIG` comment, and the handoff item text `autoMerge.requiredChecks unreadable (ci-wait.sh)`.
   - `scripts/merge.sh` header (names `ci-wait.sh` in the `<checks>` argument description) and any other script's docstring or comment that names `ci-wait.sh`. The prompt directories, the docs, the README, and the templates were searched at the base for `ci-wait` and name it nowhere, so none needs an edit; the implementer re-greps them. The allow table already emits both forms, and the migrations are frozen.
   - Parsers: the implementer greps the scripts, the bot, and the hook for any regex, `startswith`, or `in` test on a line naming `ci-wait.sh` (the search at the base found only `checks-evidence.sh`'s `sed`) and widens each to accept both names.
   - Tests that name the script, as a rule (respec 1): every test assertion, fixture string, or fake that expects text printed by a changed script, or the script's old name `ci-wait.sh`, takes the new `ci-wait.py` name. Examples found at the base: `test_ci_wait.py` runs the new `scripts/ci-wait.py` and its `usage:` assertion and docstring take the new name; `test_required_checks_end_to_end.py` (the docstring and the `ci-wait.sh exited 1` expected line); `test_babysit.py` expected printed command (now `python3 .../ci-wait.py`); `test_automerge.py` strings that feed or expect a `ci-wait.sh exited N` line from checks-evidence; `test_plugin_callers.py` (the `run-pass.py` `ci-wait` row expecting the handoff item `autoMerge.requiredChecks unreadable (ci-wait.sh)`). `test_plugin_callers.py`'s `babysit.py` `ci-wait` row needs no change (it asserts only the action prefix). `test_run_pass.py`'s `fake_plugin("ci-wait.sh")` stub keeps working through the resolver's `.sh` fallback and stays unless a break shows otherwise. No other assertion changes; the implementer lists every test it edits.
4. **Delete** `scripts/ci-wait.sh`. Its entry in the allow table needs no edit (ENG-267 derives the `bash` rule from the file's existence).

**Out of scope:** porting `checks-evidence` itself (its own ticket), `required-checks` (ENG-274), changing `ci-wait`'s behavior or fixing a bug the model exposes (that goes to BACKLOG.md as a follow-up item), `migrations/*`, and the `allow` table.

## Diagrams

```mermaid
stateDiagram-v2
  [*] --> Usage
  Usage --> [*]: bad arguments, exit 2
  Usage --> Config: arguments ok
  Config --> [*]: required-checks failed, exit 5
  Config --> Watch: names read
  Watch --> [*]: watch fails, or passes with no required names
  Watch --> Poll: watch passed or no checks, names required
  Poll --> [*]: all names pass, exit 0
  Poll --> [*]: a name failed, cancelled, skipped, or no list, exit 1
  Poll --> Poll: a name absent or pending, sleep interval
  Watch --> [*]: bound reached, exit 124
  Poll --> [*]: bound reached, exit 124
```

## Acceptance criteria

- [ ] `test_ci_wait_model.py` generates and passes a test for each transition on both impls, `sh` (the archived `.sh` at `origin.commit`, since the live file is deleted) and `py`; the model's `exits` and rows meet the Scope item 1 rules, and `test_modelcheck.py`'s check for a ported script with no model passes with `ci-wait.sh` gone and fails when the model JSON is removed
- [ ] Every case in `test_ci_wait.py` runs against `scripts/ci-wait.py` with its assertions unchanged except the script name: the bucket and matching table (pass, pending, fail, cancel, skipping, duplicates, `name` versus `workflow`, whole-name match), the config exit 5 with no `gh` call, usage errors with exit 2 and no `gh` call, and the 124 bound
- [ ] A test fails if the required names are read by anything but a subprocess of `required-checks` found through the resolver: with `ci-wait.py` and `plugin.py` copied into a temp scripts dir holding a stub `required-checks` (once as `.py`, once as `.sh`), the stub's names are the ones awaited; with no `required-checks` at all, the run exits 5 and makes no `gh` call
- [ ] When the bound is reached while `gh` hangs, the run exits 124 within a small margin of the bound, names the still-absent or pending required names on stderr (or `checks still pending` with none required), and the `gh` child process is gone afterwards (a test records its pid and asserts it)
- [ ] `checks-evidence.sh` runs `ci-wait.py`: with `ci-wait.py` stubbed in a copy of the plugin, the stub is what runs, a stub that prints the old `ci-wait.sh: bound ...` line and one that prints the new `ci-wait.py: bound ...` line each give the same `required checks absent or pending after <n>s: <names>` output, and a non-zero exit of the stub prints a `ci-wait.py exited <code>` line
- [ ] `babysit.py`'s printed wait command names `ci-wait.py` under the `python3` word once the `.py` exists (`test_babysit.py`), and `run-pass.py`'s config-exit handoff item names `ci-wait.py`
- [ ] No parser of a line naming `ci-wait` rejects the old form: a test (in `test_checks_evidence.py` or beside it) feeds the `sed`'s `ci-wait.sh:` form and passes
- [ ] `scripts/ci-wait.py`'s module docstring is the old header with the script's own name changed to `.py` and the other scripts' names as at the base; review reads it against the base header (text no test can run)
- [ ] With no --bound, a gh that exits 124 is not the bound, as at the base: a watch exiting 124 with no required names exits 124 with no bound line on stderr, and a --json read exiting 124 that lists every required name passing exits 0; model rows for both pass on the sh and py impls (rework 1)
- [ ] When ci-wait.py's process group is killed by SIGTERM or SIGINT while gh hangs under --bound, no gh process is left running past the bound (a test records gh's pid, kills the run's group with each signal, and asserts the pid is gone within a small margin of the bound) (rework 2)
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-12-22

- Underspecified: the tests Scope was a list of today's tests and omitted `test_plugin_callers.py`'s `run-pass.py` handoff row and the `test_required_checks_end_to_end.py` docstring.
- Changed: Scope 3 tests bullet is now a rule (any assertion or fake naming the old script or its printed text takes the new name) with those files as examples (respec 1); searched the tests for `ci-wait` and found no others.
- Branch work: none yet.

## Rework 1 - 2026-12-22 (review)
Source: reports/ENG-275-review-6.md; passed tips: none; bounced tip: 347c08fad093798f32aebdd300c9fd35033e86c8

### Required fixes
- [x] scripts/ci-wait.py:134 - Count a gh exit of 124 as the bound only when `--bound` was given (`if self.bound is not None and code == BOUND_REACHED:`), as at the base. Add model states `idle-watch-exits-124` (`[]`, `{"watch": 124}`) and `ci-json-exits-124` (`[ci]`, `{"json": [check("ci", "pass")], "json_code": 124}`), each with these rows:
  - `idle-watch-exits-124`, `unbounded`: exit 124, stderr `[]`. Fails now: 1 line vs 0.
  - `idle-watch-exits-124`, `bounded`: exit 124, `^{script}: bound 2s reached; checks still pending$`.
  - `ci-json-exits-124`, `unbounded`: exit 0, stderr `[]`. Fails now: exit 124 vs 0.
  - `ci-json-exits-124`, `bounded`: exit 124, `^{script}: bound 2s reached; required checks absent or pending: ci$`.
  criterion: new: With no --bound, a gh that exits 124 is not the bound, as at the base: a watch exiting 124 with no required names exits 124 with no bound line on stderr, and a --json read exiting 124 that lists every required name passing exits 0; model rows for both pass on the sh and py impls
- [x] scripts/ci-wait.py:116 - Make the bound outlive a kill of ci-wait.py, as the base's `timeout` did. Either run gh under `timeout <left>`, or keep gh in ci-wait.py's process group (no `start_new_session`; at the bound terminate `proc`, then kill it after 5 s). Add a `HangingGhTest` case:
  - Popen `ci-wait.py ... --bound 2` (`hang="watch"`) in its own session, wait for the `pids` file, and assert the gh pid is alive.
  - `os.killpg` the run with SIGTERM.
  - Assert the gh pid is gone (a zombie counts as gone) within 4 s of the start. It is alive at the current tip.
  - Register an `addCleanup` that kills the group and the pid, ignoring `ProcessLookupError`.
  criterion: new: When ci-wait.py's process group is killed while gh hangs under --bound, no gh process is left running past the bound (a test records gh's pid, kills the run's group, and asserts the pid is gone within a small margin of the bound)

## Rework 2 - 2026-12-22 (review)
Source: reports/ENG-275-review-8.md; passed tips: none; bounced tip: 2612b763026868a08aa2b4d0520a9f00f010090e

### Required fixes
- [x] scripts/ci-wait.py:120 - Replace `subprocess.run(...)` with `proc = subprocess.Popen(cmd, stdout=stdout, stderr=stderr)` inside the `try`/`except OSError`, then `code = proc.wait()`, with no `with` block, so a KeyboardInterrupt does not SIGKILL `timeout` and gh still ends at the bound. Make `test_no_gh_outlives_the_bound_after_the_run_is_killed` a table over `signal.SIGTERM` and `signal.SIGINT`, one `subTest` each:
  - Before each row, remove the `pids` file.
  - Give each row its own Popen, cleanups, and `start`.
  - Kill the group with each row's signal.
  - Precondition: gh is alive at 0.5 s. At the 4 s check, the SIGINT row has gh alive at the current tip and gone with the fix.
  criterion: 10: When ci-wait.py's process group is killed by SIGTERM or SIGINT while gh hangs under --bound, no gh process is left running past the bound (a test records gh's pid, kills the run's group with each signal, and asserts the pid is gone within a small margin of the bound)
