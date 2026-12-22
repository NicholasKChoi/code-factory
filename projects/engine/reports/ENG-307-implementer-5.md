# ENG-307 implementer report 5

- Ticket: ENG-307, branch `eng-307-drive-loop-model`, tip `c8a4e58b3a438931cc6e2273f23d985b5c0fc43b`
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-307-drive-loop-model` (created fresh, base `origin/main` = `c4a1099`; no pre-call record or own-commit check applies)
- Seven commits on the branch, none pushed.

## Files touched

- `tests/acceptance/drive_loop_stubs.py` (new): the claude stub `STUB`, `DRIVER_STUB`, `FLOCK_STUB`, `WRITE_SHIM`, `state_file`/`discovery_lock`/`discovery_off`, `stub_env` (the setup `DriveLoopTest.start` did, now returning the environment), `start`, `plugin_copy`, `driver_plugin`; moved out of `test_drive_loop.py` unchanged.
- `tests/acceptance/test_drive_loop.py`: the moved definitions removed, imported from the helper; `DriveLoopTest.start` delegates to the helper's `start`. No assertion changed.
- `tests/acceptance/modelcheck.py`: the overridable `run_path(impl, path)` hook, called once per state after the builder, its `is_` check and the input method and before `self.s.run`; the `{script}` check takes the basename of the path run; the module docstring names the hook.
- `tests/acceptance/test_modelcheck.py`: one case, `test_the_path_hook_runs_the_file_its_builder_wrote_for_both_impls`, a toy subclass whose override returns a path its builder wrote, for both impls.
- `tests/acceptance/models/drive-loop.json` (new): `kind` `loop`, `exits` `[0,1,2]`, `origin.commit` `c4a1099df1b306d8d2d0c2dd2762187f0e46f759` (tip of `origin/main`), 63 states, 9 inputs, 70 transitions, 250 `impossible` entries.
- `tests/acceptance/test_drive_loop_model.py` (new): `DriveLoopModel` (`MODEL = "drive-loop"`, a `state_`/`is_` pair per state and an `input_` per input, the start-world and end-state methods generated from tables onto a mixin), `World` (per-run copy of the plugin scripts, stub program, facts), and `ModelFileTest`, `HolderTest`, `StartMissingTest`, `PluginCopyTest`.

## How the model is built

- Start worlds (37, plus 6 lock-contention worlds) fix the board, the stub program, the loop's configuration and any edit to the plugin copy, and write them to `world.json` in the scratch; `is_<world>` reads it with the lock, log, request and marker facts. Inputs are argv and env only: `start`, `start-answer`, `start-lean`, `start-answer-lean`, `start-damaged`, and the five argument errors (`from: *`).
- End states (21) are read from the latest log's lines, both locks (the manager lock with the lease lapsed), the drive request, the rerun marker, the log count and the sessions consumed. A request write is read from the `mv`/`ln` shim's log, which records both lock states at the moment the request exists, so a request written before the release, or before the lease lapsed, fails.
- The five `*` argument-error transitions run from all 63 states, so every end-state builder runs; those builders write the world without a run (the transitions that end in the state read what the real loop left).
- Every transition copies `scripts/` (and `bot/`) into `<scratch>/plugin` through `run_path` and runs the copy; a state's install edit (a removed callee, a replaced `lock.sh`, the driver stub) is applied to the copy. The loop's `plugin_root` therefore is the copy.
- Teardown: lock holders (loop flock, discovery lock) are `Holder` processes in their own process group; the cleanup kills the group, tolerates a gone group, and asserts the process is gone. The predicates fail on a leftover loop or renewer process (`World.checked`) and on any call of the fake `gh` (it exits 99 and records the call).

## Tests run

- `python3 -m unittest test_drive_loop_model test_modelcheck test_ci_shard` (in `tests/acceptance`): 123 tests, OK.
- `test_drive_loop.py` alone (unchanged assertions): OK (run once after the move, 3m50s).
- `bot/tests` unit suite: 163 tests, OK (66 skipped: discord.py absent, as REPO.md notes).
- `commands.lint` (bash -n, py_compile, shellcheck, allow-coverage, load-budget, migration-check): exit 0.
- No codegen or build command is set.
- Invariants the tests encode: totality and reachability of the model on the live `.sh`; each exit 0/1/2 produced by a transition; the plugin check at start stops before `code-repo`, any lock, any session, any request, for every file of the checked set read from the live script; `plugin-updated` ends leave a request written only with both locks free (after the configured lease for `lock`/`plugin.py`); the copy leaves the live `scripts/` tree and the cached `old_scripts` extraction byte-identical; no pattern names an interpreter or one script extension; callee names in log predicates match both spellings.
- Acceptance spec files: none added beyond these unit-level tests (`test_drive_loop_model.py` is run through `unittest` like the other acceptance tests; no `commands.acceptanceSetup` is set).

## Pre-existing tests edited

None. `test_drive_loop.py` changed only by moving definitions out and importing them (`git diff` shows deletions plus the import line and the delegating `start`).

## Doc claims

- `modelcheck.py` docstring: "Before each run a subclass may override `run_path(impl, path)` to run another file than the one named above, for example a copy of the plugin's scripts that the state builder has altered." True: `ModelCase.run_path` and its call in `_run_transition`.
- `run_path` docstring: "The file to run for `impl` ("sh" or "py"), called once per state after its builder and input method ran; `path` is the default." True: `_run_transition`.
- `test_drive_loop_model.py` module docstring: states, `world.json`, per-test copy: `World`, `Methods`.

## Pinned outputs

None pinned from an engine beyond the patterns in the model: the log path line (`drive-<date>-<time>[_NN].md`), the loop's own stdout/stderr lines quoted in `drive-loop.json` (taken from the live `drive-loop.sh`).

## Mutation checks

`at c8a4e58b3a438931cc6e2273f23d985b5c0fc43b 241fdb9cda59496c`

Ran in the `mutate-307` scratch (`checkout.sh scratch ... mutate-307 eng-307-drive-loop-model eng-307-drive-loop-model`), each break reset with `git checkout -- .` (plus `git clean` of untracked files) before the next, `PYTHONDONTWRITEBYTECODE=1`. No provisioning was needed (no dependency install, no codegen). `tree-record.sh` of the task checkout before the scratch: empty status listing, hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`; after: empty listing, hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`; identical. Scratch removed. The failing line is in the mutated file, which is shifted by the lines the break added or removed above it (noted where it differs).

| item | break | alternative | failing line |
|---|---|---|---|
| tests/acceptance/test_drive_loop_model.py:564 | `hold_manager` runs `lock.sh status` in place of `acquire` | | tests/acceptance/test_drive_loop_model.py:564 |
| tests/acceptance/test_drive_loop_model.py:705 | `exits` rewritten to `[0,1]` and every exit-2 transition to exit 1 | | tests/acceptance/test_drive_loop_model.py:707 |
| claim tests/acceptance/test_drive_loop_model.py:705 every exit | modelcheck.py `_check` of "exit code used by no transition" removed and every exit-2 transition made exit 1 | | tests/acceptance/test_drive_loop_model.py:709 |
| tests/acceptance/test_drive_loop_model.py:707 | `exits` `[0,1]`, exit-2 transitions to exit 1 | | tests/acceptance/test_drive_loop_model.py:707 |
| tests/acceptance/test_drive_loop_model.py:709 | modelcheck.py used-exit check removed, exit-2 transitions to exit 1 | | tests/acceptance/test_drive_loop_model.py:709 |
| tests/acceptance/test_drive_loop_model.py:711 | a transition's stderr pattern `^bash ` | the rejected alternative: a pattern that names the interpreter | tests/acceptance/test_drive_loop_model.py:716 |
| claim tests/acceptance/test_drive_loop_model.py:711 interpreter | stderr pattern `^python3 ` | | tests/acceptance/test_drive_loop_model.py:716 |
| claim tests/acceptance/test_drive_loop_model.py:711 one script extension | stderr pattern `^x.sh `, and `^x\\.py ` | one extension pinned | tests/acceptance/test_drive_loop_model.py:716 |
| tests/acceptance/test_drive_loop_model.py:714 | every transition's stdout and stderr lists emptied | | tests/acceptance/test_drive_loop_model.py:714 |
| tests/acceptance/test_drive_loop_model.py:716 | stderr pattern `^bash ` (also python3, `.sh`, `.py`: four breaks) | | tests/acceptance/test_drive_loop_model.py:716 |
| tests/acceptance/test_drive_loop_model.py:718 | `LOG["not_run"]` made `next\.sh` only | the `.sh`-only spelling | tests/acceptance/test_drive_loop_model.py:730 |
| claim tests/acceptance/test_drive_loop_model.py:718 both spellings | `LOG["refused"]` `allow\.py` only | the `.py`-only spelling | tests/acceptance/test_drive_loop_model.py:730 |
| tests/acceptance/test_drive_loop_model.py:729 | `LOG["discovery_due_failed"]` `discovery\.sh` only (row key discovery_due_failed, ext py) | | tests/acceptance/test_drive_loop_model.py:730 |
| tests/acceptance/test_drive_loop_model.py:730 | `LOG["install"]` made `\S+\.sh` (row install, ext py) and `LOG["updated"]` the same (row updated, ext py) | | tests/acceptance/test_drive_loop_model.py:730 |
| tests/acceptance/test_drive_loop_model.py:732 | `World.checked` raise replaced by `pass` | | tests/acceptance/test_drive_loop_model.py:742 |
| claim tests/acceptance/test_drive_loop_model.py:732 the stub is first on PATH and fails the run | `PATH` of the checked env set to `/nonexistent` | | tests/acceptance/test_drive_loop_model.py:736 |
| tests/acceptance/test_drive_loop_model.py:736 | `PATH` `/nonexistent` | | tests/acceptance/test_drive_loop_model.py:736 |
| tests/acceptance/test_drive_loop_model.py:738 | `install_shims` writes a `gh` that only exits 99 | | tests/acceptance/test_drive_loop_model.py:738 |
| tests/acceptance/test_drive_loop_model.py:739 | `World` initial `name` `"x"` | | tests/acceptance/test_drive_loop_model.py:739 |
| tests/acceptance/test_drive_loop_model.py:742 | `World.checked` raise replaced by `pass` | | tests/acceptance/test_drive_loop_model.py:742 |
| tests/acceptance/test_drive_loop_model.py:745 | `from test_drive_loop import DriveLoopTest` added to the model test | the import the ticket forbids | tests/acceptance/test_drive_loop_model.py:754 (755 in the mutated file) |
| tests/acceptance/test_drive_loop_model.py:754 | same import | | tests/acceptance/test_drive_loop_model.py:754 (755 in the mutated file) |
| tests/acceptance/test_drive_loop_model.py:759 | `Holder` code without its `flock` | | tests/acceptance/test_drive_loop_model.py:764 |
| claim tests/acceptance/test_drive_loop_model.py:759 holds its lock | `Holder` code without its `flock` | | tests/acceptance/test_drive_loop_model.py:764 |
| claim tests/acceptance/test_drive_loop_model.py:759 until it is stopped | `Holder.stop` body replaced by `pass` | | tests/acceptance/test_drive_loop_model.py:768 (762 in the mutated file) |
| tests/acceptance/test_drive_loop_model.py:764 | `Holder` code without its `flock` | | tests/acceptance/test_drive_loop_model.py:764 |
| tests/acceptance/test_drive_loop_model.py:766 | `_alive` returns False | | tests/acceptance/test_drive_loop_model.py:766 |
| tests/acceptance/test_drive_loop_model.py:768 | `Holder.stop` body replaced by `pass` (the holder lives at most 30 s) | | tests/acceptance/test_drive_loop_model.py:768 (762 in the mutated file) |
| tests/acceptance/test_drive_loop_model.py:785 | drive-loop.sh install-incomplete exit 1 changed to exit 3 | | tests/acceptance/test_drive_loop_model.py:785 |
| tests/acceptance/test_drive_loop_model.py:787 | drive-loop.sh `echo "$log"` before the stderr line removed | | tests/acceptance/test_drive_loop_model.py:787 |
| tests/acceptance/test_drive_loop_model.py:790 | log text `stopped: the plugin install is incomplete` changed to `stopped: install broken` | | tests/acceptance/test_drive_loop_model.py:790 |
| tests/acceptance/test_drive_loop_model.py:791 | log line prints `x.sh` for `$missing` | | tests/acceptance/test_drive_loop_model.py:791 |
| tests/acceptance/test_drive_loop_model.py:793 | stderr text changed to `install broken: $missing` | | tests/acceptance/test_drive_loop_model.py:793 |
| tests/acceptance/test_drive_loop_model.py:794 | stderr line prints `x.sh` for `$missing` | | tests/acceptance/test_drive_loop_model.py:794 |
| tests/acceptance/test_drive_loop_model.py:795 | the flock file created before the plugin check (start check "after the locks") | | tests/acceptance/test_drive_loop_model.py:795 |
| tests/acceptance/test_drive_loop_model.py:796 | `lock.sh acquire` run before the plugin check | | tests/acceptance/test_drive_loop_model.py:796 |
| tests/acceptance/test_drive_loop_model.py:797 | the claude stub called before the plugin check | | tests/acceptance/test_drive_loop_model.py:797 |
| tests/acceptance/test_drive_loop_model.py:798 | a drive request written before the plugin check | | tests/acceptance/test_drive_loop_model.py:798 |
| tests/acceptance/test_drive_loop_model.py:800 | the plugin check moved after the `code-repo` call | the rejected alternative: check after `code-repo` | tests/acceptance/test_drive_loop_model.py:785 (127 != 1) |
| claim tests/acceptance/test_drive_loop_model.py:800 each file of the set | `plugin_files` array renamed in drive-loop.sh so the test reads none | | tests/acceptance/test_drive_loop_model.py:803 |
| tests/acceptance/test_drive_loop_model.py:803 | `plugin_files=(` renamed `plugins_files=(` | | tests/acceptance/test_drive_loop_model.py:803 |
| tests/acceptance/test_drive_loop_model.py:807 | row code-repo.sh: loop skips it (`[[ $f == code-repo.sh ]] && continue`) | | tests/acceptance/test_drive_loop_model.py:814 via 785 |
| claim tests/acceptance/test_drive_loop_model.py:807 row next.sh | loop skips next.sh | | tests/acceptance/test_drive_loop_model.py:814 via 790 |
| claim tests/acceptance/test_drive_loop_model.py:807 row discovery.sh | loop skips discovery.sh | | tests/acceptance/test_drive_loop_model.py:814 via 790 |
| claim tests/acceptance/test_drive_loop_model.py:807 row usage-cap.py | loop skips usage-cap.py | | tests/acceptance/test_drive_loop_model.py:814 via 785 |
| claim tests/acceptance/test_drive_loop_model.py:807 row run-pass.py | loop skips run-pass.py | | tests/acceptance/test_drive_loop_model.py:814 via 790 |
| claim tests/acceptance/test_drive_loop_model.py:807 row plugin.py | loop skips plugin.py and ignores a failed resolver | | tests/acceptance/test_drive_loop_model.py:814 via 787 |
| claim tests/acceptance/test_drive_loop_model.py:807 row lock | resolver skips `lock` | | tests/acceptance/test_drive_loop_model.py:814 via 787 |
| claim tests/acceptance/test_drive_loop_model.py:807 row agent-cap-guard | resolver skips it | | tests/acceptance/test_drive_loop_model.py:814 via 790 |
| claim tests/acceptance/test_drive_loop_model.py:807 row agent-foreground-guard | resolver skips it | | tests/acceptance/test_drive_loop_model.py:814 via 790 |
| claim tests/acceptance/test_drive_loop_model.py:807 row agent-phase | resolver skips it | | tests/acceptance/test_drive_loop_model.py:814 via 790 |
| tests/acceptance/test_drive_loop_model.py:811 | `ghost.sh` added to `plugin_files` | | tests/acceptance/test_drive_loop_model.py:811 |
| tests/acceptance/test_drive_loop_model.py:814 | each row break above; the failing assertion is the one in `assert_stopped` named after "via" | | tests/acceptance/test_drive_loop_model.py:785 |
| tests/acceptance/test_drive_loop_model.py:816 | resolver failure no longer reported (`|| return 1`) | | tests/acceptance/test_drive_loop_model.py:787 |
| tests/acceptance/test_drive_loop_model.py:818 | resolver failure no longer reported (`|| return 1`) | | tests/acceptance/test_drive_loop_model.py:787 |
| tests/acceptance/test_drive_loop_model.py:828 | the first state's pass removes nothing | | tests/acceptance/test_drive_loop_model.py:833 |
| claim tests/acceptance/test_drive_loop_model.py:828 live scripts untouched | a stray file written into the live `scripts/` | | tests/acceptance/test_drive_loop_model.py:837 (838 in the mutated file) |
| claim tests/acceptance/test_drive_loop_model.py:828 cached extraction untouched | a stray file written into the `old_scripts` directory | | tests/acceptance/test_drive_loop_model.py:838 (839 in the mutated file) |
| tests/acceptance/test_drive_loop_model.py:833 | the first run's pass removes nothing | | tests/acceptance/test_drive_loop_model.py:833 |
| tests/acceptance/test_drive_loop_model.py:834 | both runs share one plugin copy directory (no copy per run) | the rejected alternative: a shared directory | tests/acceptance/test_drive_loop_model.py:834 (832 in the mutated file) |
| tests/acceptance/test_drive_loop_model.py:835 | the second state removes `agent-phase.sh` instead of the cap guard | | tests/acceptance/test_drive_loop_model.py:835 |
| tests/acceptance/test_drive_loop_model.py:836 | the first state also removes the cap guard | | tests/acceptance/test_drive_loop_model.py:836 |
| tests/acceptance/test_drive_loop_model.py:837 | a stray file written into the live `scripts/` | | tests/acceptance/test_drive_loop_model.py:837 (838 in the mutated file) |
| tests/acceptance/test_drive_loop_model.py:838 | a stray file written into the `old_scripts` directory | | tests/acceptance/test_drive_loop_model.py:838 (839 in the mutated file) |
| tests/acceptance/test_modelcheck.py:370 | `_run_transition` ignores the hook (`run = path`) | the rejected alternative: the default path run | tests/acceptance/test_modelcheck.py:395 |
| claim tests/acceptance/test_modelcheck.py:370 runs the file its builder wrote | hook called before the builder (result computed first, used for the run) | path resolved before the builder | tests/acceptance/test_modelcheck.py:400 |
| claim tests/acceptance/test_modelcheck.py:370 for both impls | hook ignored for `py` only; and for `sh` only | | tests/acceptance/test_modelcheck.py:400 |
| tests/acceptance/test_modelcheck.py:394 | `{script}` basename taken of the default path, not the path run | | tests/acceptance/test_modelcheck.py:394 |
| tests/acceptance/test_modelcheck.py:395 | hook ignored | | tests/acceptance/test_modelcheck.py:395 |
| tests/acceptance/test_modelcheck.py:400 | hook ignored for `py`, for `sh`, and called before the builder | | tests/acceptance/test_modelcheck.py:400 |

Breaks of the loop the model transitions must catch (the generated transition tests, not `mutation-items.sh` items); each failed on the transition's own `is_<to>` or exit check:

| break (drive-loop.sh) | transition | failing check |
|---|---|---|
| `plugin_updated && break` replaced by `false && break` | `updated-pass1-next`, `updated-pass1-self` | `modelcheck.py` "is_updated is false after the input; true: ['ended-twice']" |
| the drive-request write after a yield removed | `yield-yield-waiting`, `yield-yield-after-pass` | "is_yielded is false after the input" |
| the manager-lock release after an end removed | `yield-yield-waiting`, `updated-pass1-next` | "is_yielded / is_updated is false" (lock not lapsed) |
| second consecutive failed pass no longer stops (`-ge 3`) | `start-fail-twice` | exit code 0 != 1 |
| the lease wait dropped | `updated-between-lock`, `updated-pass1-plugin-py` | "is_updated is false" (request written with the manager lock held) |
| the request written before the release | `updated-pass1-guard`, `yield-yield-waiting` | "is_updated / is_yielded is false" (the shim's first line shows the manager lock held) |
| a `gh pr merge` call in the loop | `start-idle` | "is_idle raised AssertionError: the loop called gh" |

## Verification of the ticket's criteria

- `load_model` accepts the model; the model test passes on the live `.sh` for every transition (123 tests above, model alone about 110 s, each run inside `fixture.TIMEOUT`).
- Exits 0, 1, 2: `ModelFileTest.test_every_exit_is_produced_by_a_transition`.
- Item 6 cases: the argument errors (`unknown-option`, `no-project`, `not-a-project`, `bad-context-cap`, `bad-usage-cap`); lock contention (flock held, queued rerun, interactive and other manager, each with and without `--from-answer`, deferred request full and lean, a lean request never replacing a full one); pass endings (idle, pass cap, wait pick, backlog-debug forced twice and lean drained, fail twice, noplugin, proxy refused, limit wait, usage-cap pause and three waits, capped twice, unfinished agent); yield at start and between passes with full and lean requests and a failing write; install incomplete at start (`start-damaged`, plus the table test over the checked set read from the script, plus the `plugin.py` resolver failure); `plugin-updated` between the start check and the post-lock check (guard, `lock`, `plugin.py` via a `lock.sh` wrapper in the copy) and during pass 1 (guard, `lock`, `plugin.py`, `next`, the loop's own file) with `CODE_FACTORY_LOCK_LEASE=2`; discovery (due, error session, noplugin, lock held, `due` exit 2); pass driver (ok, handoff, usage-limit, failure); rerun with `--lean` carried over.
- Mapping: `from` builder = the `state_*` method of the world named in the transition; `to` predicate = the `is_*` of the end state.

## Codegen, build, lint

No codegen or build command is set. Lint: exit 0 (see above). shellcheck ran (installed).

## Invariant check

- Merging stays gated: the fake `gh` records any call and the predicates fail the run; no test path reaches `gh pr`.
- No other INVARIANTS.md entry covers `tests/acceptance/**`.
- Rules agree across agents: no prompt or doc file changed.

## Unverified assumptions

None added. The ticket's existing assumption (the loop takes `plugin_root` from its own location; `flock`, `date` and `sleep` resolve from `PATH`) is what the copy and the shims rely on; `sleep` is now also shadowed by a shim (renewer wait 20 s becomes 0.2 s) and `mv`/`ln` by the request-write recorder, both on `PATH` as the existing tests do.

## Defects fixed in code this ticket adds or changes

- A first `gh` check passed against the fixture's own `gh` stub; the test now checks the installed stub's content (`test_the_gh_stub_fails_a_run_that_calls_it`).
- A request written before a manager-lock release was missed when only the last recorded write was compared; the predicates now compare the whole recorded list.
- `mutation-items`-driven rewrites: the path-hook test now proves the copy ran (a log the copies write) and returns the builder's file only once it exists.

## Out-of-scope findings

None found in code the diff does not touch. Notes for the port tickets: builders that write `lock.sh`/`run-pass.py` into the copy and `START["pass1-*"]` removals name `.sh` files and are the places an `.py` port edits (ticket item 8).

## Verdict

verdict: needs_review
tip: c8a4e58b3a438931cc6e2273f23d985b5c0fc43b
