# ENG-307: Add the total state-machine model and model test for drive-loop.sh

- **Type**: Chore
- **Component**: scripts
- **Milestone**: M7
- **Priority**: high
- **Risk**: standard
- **Invariants**: Merging stays gated (Paths include scripts/**; the model only runs the loop under test, whose stubs never reach a real `gh pr`)
- **Unverified assumptions**: `ModelCase` (ENG-264) lets a subclass supply the script path it runs per test, after the `state_<id>` builder has run, so a transition can run the loop from a per-test copy of the resolved impl's `scripts/` directory; a `bash` running `drive-loop.sh` from `<old>/scripts/` (the `git archive` extraction) takes `plugin_root` from its own location, so the copy and the extraction behave alike; the loop's `flock` and `date` calls resolve from `PATH` so a test's stub directory shadows them as `test_drive_loop.py` already does
- **LOC estimate**: 0 (test-only: `tests/acceptance/models/drive-loop.json`, `tests/acceptance/test_drive_loop_model.py`, and a stub helper module are the whole change; no business logic changes)
- **Depends on**: ENG-264, ENG-266, ENG-267
- **On merge**: none
- **Source**: `design/M7.md` "State machine model", Behavior rules "port of `<name>`" and "model checker" (`loop` kind, teardown), criterion M7.6; `plans/M7.md` row AQ1 and "split ports"

## Context

M7 ports `scripts/drive-loop.sh` to Python as the last port, and that port must pass a total state-machine model on the old `.sh` and the new `.py`. This ticket writes the model and its `ModelCase` test against the live `.sh` only, in the end state ENG-266 leaves it (with the `plugin-updated` end), so the port ticket starts from a model already known to pass on the shell original. The change is test-only.

## Scope

This is a Chore: it adds tests and test data only, changes no behavior an owner or user sees, and edits no pre-existing test assertion. The model format, totality, `ModelCase`, `loop` kind, and `from modelcheck import ModelCase` are the design's and ENG-264's (state of the code after that ticket); use their names exactly. `kind` is `loop`. The loop's state at exit is the `to` state, as the design's `loop` rule says.

1. `tests/acceptance/models/drive-loop.json` (new): `script` `drive-loop`; `origin.path` `scripts/drive-loop.sh`; `origin.commit` the tip of `origin/main` at implementation time (a commit whose tree holds `scripts/drive-loop.sh` with ENG-266 merged; the port ticket resets it to its own base); `exits` `[0, 1, 2]` (the header's codes). State, input, and transition ids, and how the argument and stub-scenario space splits into inputs, are the implementer's (design, Left to tickets), subject to the coverage rules. Every (state, input) pair is a transition or an `impossible` entry with a real `why` (Totality). A transition whose outcome depends on timing is split into inputs that set the timing through the loop's env (debounce, retry wait, limit wait, the usage-cap values), never by sleeping.
2. `tests/acceptance/test_drive_loop_model.py` (new): `from modelcheck import ModelCase`; one subclass with `MODEL = "drive-loop"` and a `state_<id>`, `is_<id>`, `input_<id>` method for every state and input. States are observable phases of the world the loop runs in or leaves: which locks are held, the log's last lines, the drive and rerun marker files, how many stub steps were consumed. `is_<id>` predicates read those, and they stay disjoint. Each transition runs the loop to its exit under the stubs inside `fixture.TIMEOUT`.
3. Stubs: the `claude` stub (`CLAUDE_BIN`, `STUB_STEPS`) and the pass-driver stub that `test_drive_loop.py` defines (`STUB`, `DRIVER_STUB`, and the setup `DriveLoopTest.start` and `driver_plugin` do) are moved into one helper module under `tests/acceptance/` that both test files import. Importing `test_drive_loop` from the model test would make `unittest discover` run its tests twice, so it must not. `test_drive_loop.py` keeps every assertion and imports the moved names. Add a fake `gh` on `PATH` that fails the test when called (a loop run must never reach it), and a fake `systemctl` only if a transition needs one.
4. Plugin copy: every transition runs the loop from a per-test copy, inside the scratch, of the resolved impl's `scripts/` directory (and any other plugin file the loop reads), through `ModelCase`'s path override, so a state can delete or replace a callee in the copy and never touches the live tree or the cached `old_scripts` directory. If the override cannot supply a per-test path, add the smallest change to `modelcheck.py` that does, with a case in `test_modelcheck.py`, and say so in the report.
5. Coverage, as a rule: every exit in `exits` is produced by a transition that runs on the live `.sh`, and each case below has a transition whose `from` builder puts the world in that case and whose `to` predicate reads what the loop left:
   - Argument and environment errors before any lock: an unknown option, a missing project argument, a directory that is not a project, and a context cap or usage cap value the header rejects.
   - Lock contention: this project's loop flock already held (a plain start exits 1; `--from-answer` queues a rerun marker and exits 0); the manager lock held by an interactive session or by another manager, each with and without `--from-answer`, the deferred case leaving a drive request.
   - Pass endings: a pass that changes nothing; changed passes up to the pass cap; a `wait` pick and a `drained` pick (the latter under `--lean`) ending before the pass with no session started; a failed pass retried once and then stopped; a `noplugin` pass; a proxy-refused pass; a usage-limit pass waited out; the usage-cap pause and the stop after three waits; two capped passes with no change; two forced picks with no change; an unfinished background agent counted as a change.
   - Yield: a live yield request at loop start and between passes, with a full drive request and with a `--lean` one, and a `--lean` request never replacing a full one; a request write that fails exits 1.
   - `plugin-updated`: each file in the end-state literal-path set (the loop's own file, the code-repo, next, discovery, usage-cap, and run-pass scripts) missing at loop start or removed during pass 1 ends the loop with no further session, except a code-repo script missing at loop start, which the `.sh` calls before the check and so fails under `set -e` (the model records that exit, as ENG-309 keeps it), and `lock` or a guard with no form present ends it too. The own-file case removes the file from the copy during a stub session, since a deleted file cannot start. After this end both locks are free and a drive request exists.
   - Discovery: not due; skipped because the discovery lock is held; `due` exiting something other than 0 or 1; a session that errors and goes on to pass 1; a `noplugin` session that stops with exit 1 and a rerun marker.
   - Pass driver: `passDriver: script` with each driver exit the header documents (ok, needs-manager handoff, usage-limit, any other failure).
   - Rerun: an answer queued as the loop ends starts the loop again (the restart reaches a second run of the stub), with `--lean` carried over.
6. Patterns hold on the future `.py` too: stdout and stderr patterns that name the script use `{script}`; no pattern or predicate pins an interpreter word or `bash`; a predicate that reads a log line naming another script (`next.sh pick`, `discovery.sh due exited`, the proxy-refused stop text that names the allow script) accepts both the `.sh` and `.py` name, since the design changes those names in the callees' ports and every parser accepts both.
7. Teardown: the loop runs to its exit inside each test. Anything a builder leaves running (a process holding the project's flock or the manager lock, a lingering stub process) is started in its own process group, and its cleanup kills the group, tolerates a group already gone, and asserts the process is gone (CLAUDE.md). A leftover lock-renewer fails the test.
8. `tests/acceptance/test_drive_loop.py` and `scripts/drive-loop.sh` keep behavior; only the moved stub definitions change place. Adding test files needs no edit to the CI workflow (the shard list picks them up by glob). No doc or comment becomes untrue: searched the docs, the readme, the prompts, `CLAUDE.md`, and the acceptance tests for statements about the set of model files, `test_*_model.py` names, or where the loop's stubs live; none.

**Out of scope:** `scripts/drive-loop.py`, caller edits, deleting `drive-loop.sh`, any assertion change in `test_drive_loop.py`, changes to `scripts/drive-loop.sh` or `scripts/run-pass.py`, interleaving and concurrency beyond the lock-contention cases above, models for other scripts.

## Diagrams

Single-component change outside the core control loop (a test of it only); no diagram required.

## Acceptance criteria

- [ ] `load_model` accepts `tests/acceptance/models/drive-loop.json` (totality, reachability, every exit in `exits` used), and the model test passes on the live `drive-loop.sh` for every transition inside `fixture.TIMEOUT`
- [ ] A test reads the model and asserts each of exits 0, 1, and 2 is produced by at least one transition, and that the input set covers an unknown-option run, a lock-contention run, a `plugin-updated` run, a yield run, and a pass-driver run
- [ ] Each case listed under Scope item 5 has a transition whose `from` builder constructs that case and whose `to` predicate reads the observable result; a mutation of the live loop that stops it ending on a missing callee, drops the drive request after a yield, keeps the manager lock after an end, or lets a second consecutive failed pass retry again fails a model test (the implementer records each mutation and the failing test in the report)
- [ ] A transition that calls `gh` fails its test
- [ ] Each transition runs the loop from a per-test copy of the plugin scripts: after the run, the live `scripts/` tree and the cached `old_scripts` directory are byte-identical to before (a test compares them), and two transitions that delete different callees do not affect each other
- [ ] No model pattern or predicate pins `bash`, an interpreter word, or one script extension: a test over the JSON asserts no `stdout`/`stderr` pattern contains them, and a predicate that reads a log line naming another script matches both the `.sh` and the `.py` spelling
- [ ] After every transition no process the test started (loop, lock renewer, lingering stub, builder-held lock holder) is still running, and the project's flock and manager lock are free unless the transition's `to` state says one is held
- [ ] `test_drive_loop.py` keeps every assertion and its tests run once under `unittest discover` (a test counts them); no test file other than `test_drive_loop_model.py` and the helper module is added, and `scripts/drive-loop.sh` is unchanged
- [ ] `commands.lint` passes, and `test_ci_shard.py`, the load-budget test, and the allow-coverage test keep passing
- [ ] No INVARIANTS.md regressions

## Open questions

none
