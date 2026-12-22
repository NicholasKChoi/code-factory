# ENG-307 review 6

- Branch `eng-307-drive-loop-model`, tip `c8a4e58b3a438931cc6e2273f23d985b5c0fc43b`, base `origin/main` (`c4a1099`). First review of this ticket (full diff).
- Scratch: `review-eng-307-drive-loop-model`. Type Chore, so this gate also stands in for acceptance-test.

## Blocking findings

1. `tests/acceptance/test_drive_loop_model.py:479-483` (`END_SPEC`), `:336-337` (`end_kind`) - test - The `stopped` and `stopped-queued` end states accept any `stopped: ` line and never read how many sessions or waits came before the stop. So four Scope item 6 cases cannot fail when the loop stops at the first occurrence instead of the second (or fourth). I reproduced each one in the review scratch: after the break, the transition still passed.
   - `scripts/drive-loop.sh:838` `$failed -ge 2` changed to `-ge 1` (no retry). `test_sh_start_fail_twice` and `test_sh_start_driver_fails` pass. This is "a failed pass retried once and then stopped".
   - `:851` `capped >= 2` changed to `>= 1`. `test_sh_start_capped_twice` passes.
   - `:624` `usage_waits >= 3` changed to `>= 1`. `test_sh_start_usage_cap_stuck` passes.
   - the forced-pick `skipped >= 2` changed to `>= 1`. `test_sh_start_backlog_debug` passes.

   Why it matters: criterion 3 requires a `to` predicate that reads the observable result of each case, and the design's states include "stub step consumed". Today these four transitions check only the exit code and that some stop line exists.

   Direction: give each end state the sessions it expects (the `counter` file, `World.sessions`) and the stop text that is its own. One way is a sessions column in `END_SPEC` that `end_kind` compares, plus one `LOG` key per stop cause:
   - `two passes in a row changed nothing despite`
   - the capped-twice stop line
   - `after 3 waits`
   - `pass failed \(`

   Split `stopped` into one end state per cause where the text differs. Values at the base and under each break above:
   - fail-twice: sessions 2 at the base, 1 under the break.
   - driver-fails: driver calls (`driver-counter`) 2 at the base, 1 under the break.
   - capped-twice: sessions 2, 1 under the break.
   - backlog-debug: sessions 2, 1 under the break.
   - usage-cap-stuck: probe calls in `probes.jsonl` 4 (one per over reading), 2 under the break.

   The same column covers `not-run`, whose state text says "no session started" (sessions 0) and which no predicate checks today.
2. `tests/acceptance/test_drive_loop_model.py:324-328` (`end_kind`, `updated`) - test - The `updated` end state does not check which file the `plugin-updated:` line names, or that no session ran after the removal. Scope item 6 requires both ("the `plugin-updated:` log line naming the file, no further session"). Reproduced:
   - `scripts/drive-loop.sh:708` printing the constant `drive-loop.sh` instead of `$missing`: `test_sh_updated_pass1_next`, `_pass1_guard`, `_between_guard` and `_pass1_lock` all pass.
   - `:728` `plugin_updated && break` changed to `(( n > 2 )) && plugin_updated && break`, so pass 2's session runs after the removal: `test_sh_updated_pass1_self`, `_pass1_next` and `_pass1_guard` pass.

   Direction:
   - Record the removed name in `world.json` when the state builds (the `target` of `pass1-*` and `removes_after_acquire`). Have the predicate check that the `LOG["updated"]` group names it, accepting the `.sh`/`.py` spelling and the ` (.py or .sh)` form. At the base the group is `next.sh`, or `agent-cap-guard (.py or .sh)` for the guard. Under the break it is `drive-loop.sh`.
   - Check sessions: 1 for the `pass1-*` worlds at the base, 2 under the second break. For `between-*` it is 0.
3. `tests/acceptance/test_drive_loop_model.py:338-341` (`discovered-error`) - test - The state text says "a discover session errored and the loop went on to pass 1", but the predicate reads only the `discovery: error due=` line. Reproduced: with `[[ $result == error ]] && passes=no` added before `scripts/drive-loop.sh:691`, so an errored discovery runs no pass 1, `test_sh_start_discovery_error` still passes. Scope item 6 names "a session that errors and goes on to pass 1". Direction: check sessions 2 (the discover session plus pass 1) for `discovered-error`, and likewise for `discovered`. Under the break it is 1.
4. `tests/acceptance/test_drive_loop_model.py:816` - test - The test name `test_a_resolver_that_fails_for_another_reason_names_plugin_py` makes two claims, "fails for another reason" and "names plugin.py". The Mutation checks of `ENG-307-implementer-5.md` hold no `claim tests/acceptance/test_drive_loop_model.py:816` row for either. The item rows for 816 and 818 break only the reporting of the failure (`|| return 1`, failing at 787). Direction: add a claim row for each claim, each with a failing assertion that checks it:
   - for "names plugin.py": the resolver-failure branch echoes a different name (for example `lock`), failing at 791 or 794.
   - for "fails for another reason": a break that treats the syntax error as no failure.
5. `tests/acceptance/test_drive_loop_model.py:745` - test - The test name `test_test_drive_loop_tests_run_once_under_discovery` claims "run once". The record has item rows for 745 and 754 but no `claim tests/acceptance/test_drive_loop_model.py:745` row. Direction: add the claim row "run once". The existing break (the `from test_drive_loop import DriveLoopTest` import, failing at 754) serves as its failing assertion.

## Acceptance criteria

1. `load_model` accepts the model, and every transition passes on the live `.sh` inside `fixture.TIMEOUT`: **pass**, on the implementer's recorded run (123 tests OK). I ran 17 of the transitions plus `test_modelcheck` and `test_ci_shard` at the tip, all OK.
2. A test asserts that exits 0, 1 and 2 are each produced by a transition: **pass** (`ModelFileTest.test_every_exit_is_produced_by_a_transition`, record rows 705/707/709).
3. Each Scope item 6 case has a `from` builder that builds it and a `to` predicate that reads the result, and the four named removals each fail a transition: **fail**. The four named removals fail, per the record's loop-break table. The predicates for fail-twice, capped-twice, usage-cap-stuck, backlog-debug, plugin-updated (file named, no further session) and discovery-error (goes on to pass 1) do not read the result (findings 1-3).
4. Every file of the checked set missing at start gives exit 1, the log and stderr lines, no lock, no session and no request, and a test fails if the check moves: **pass**. `StartMissingTest` reads `plugin_files` from the live script and asserts the list is non-empty. The record covers the move after `code-repo` (127 != 1) and after the locks (795/796).
5. `lock` or `plugin.py` removed in pass 1 gives a request only after the lease, and a guard removed gives the request at once: **pass**, on the record. `WRITE_SHIM` takes a `lock.sh status` reading with lease 2 at the moment of the write, and `end_kind` requires `flock=free manager=free`. The record shows the lease-wait drop and the early write both failing.
6. The path hook runs the override's path for both impls, resolved after the builder: **pass**. The `modelcheck.py` hook is called after the builder, its `is_` check and the input. The `test_modelcheck.py` case and its claim rows are in the record, and `test_modelcheck` passes (44 tests OK together with `test_ci_shard`).
7. A transition that calls `gh` fails: **pass** (`GH_SHIM`, `World.checked`, `test_the_gh_stub_fails_a_run_that_calls_it`).
8. Per-test plugin copy: the live `scripts/` and the cached `old_scripts` are byte-identical afterwards, and two transitions do not affect each other: **pass** (`PluginCopyTest`, `tree_hash`).
9. No pattern pins `bash`, an interpreter or one extension, and the log predicates match both spellings: **pass** (`ModelFileTest` 711/718; the regexes at `LOG` lines 50-65).
10. No leftover process after a transition, and locks free unless the `to` state holds one: **pass**. `World.checked` fails on a live loop or renewer under the copy. `Holder` kills its process group, tolerates a gone group, and asserts the process is gone. `end_kind` requires the flock free and the manager lease lapsed.
11. `test_drive_loop.py` keeps every assertion and runs once, no other test file is added, and `drive-loop.sh` is unchanged: **pass**. An AST comparison shows `STUB`, `DRIVER_STUB`, `FLOCK_STUB`, `WRITE_SHIM`, `state_file`, `discovery_lock`, `discovery_off`, `plugin_copy` and `driver_plugin` are identical to the base. `start`'s body moved unchanged into `stub_env` plus `start`. The only new files are `drive_loop_stubs.py`, `test_drive_loop_model.py` and `models/drive-loop.json`. `scripts/drive-loop.sh` is not in the diff.
12. `commands.lint` passes, and `test_ci_shard`, load-budget and allow-coverage keep passing: **pass** (I ran `commands.lint`: exit 0, shellcheck ran; `test_ci_shard` OK).
13. No INVARIANTS.md regressions: **pass** (below).

## Invariants

- **Merging stays gated** (Paths `scripts/**`): holds. The diff changes no script. Every model run has a `gh` on `PATH` that exits 99 and records the call, and the predicates fail on that record.
- **Rules agree across agents**, **Plugin paths stay portable**, **State upgrades**, **No owner answer is lost**: their paths are not touched.

## Contract and checklist

- Chore check: no behavior the owner sees changes. No pre-existing test assertion changed: the `test_drive_loop.py` diff is moved definitions, one import line, and `start` delegating to the helper. The `modelcheck.py` change is the item 4 hook only, and its docstring claims hold (`run_path` and its call in `_run_transition`).
- spec-checklist: the Key surfaces are untouched; nothing out of scope is implemented (no `drive-loop.py`, no script or caller change); no open question is answered; the names `run_path`, `ModelCase`, `MODEL` and `kind: loop` follow the ticket and the design.
- `mutation-items.sh check` over `origin/main` with `ENG-307-implementer-5.md`: it printed only `skipped tests/acceptance/models/drive-loop.json: unrecognized test file kind` (exit 0), so the hash is current and every item has a row. The claim rows I read by hand are findings 4-5.

## Bot reconciliation

No `reviewBot` block in REPO.md, so there was no bot run.

## Non-blocking notes

- `restarted`/`restarted-lean` (`end_kind` :333) read two logs but not that the restart reached a second stub run (Scope item 6 "Rerun"). Also, `all(...)` over `prompts` is true when there are no prompts. A sessions check (finding 1's column) covers both.
- `StartMissingTest` hard-codes `lock` in front of `array("guards")` instead of reading `plugin_resolved`. This is fine at the base, but a port that renames `lock` must edit the test.
- To reproduce findings 1-3 I ran single generated transition tests in my review scratch against single-line breaks of `drive-loop.sh`, each reset with `git checkout --` and `git diff --exit-code` before the next. I ran no full suite and no `commands.acceptance`.

## Coverage

- Reviewed in full:
  - `tests/acceptance/test_drive_loop_model.py`
  - `tests/acceptance/drive_loop_stubs.py`
  - the `modelcheck.py`, `test_modelcheck.py` and `test_drive_loop.py` diffs
  - `models/drive-loop.json`: transitions, state and input text, initial set. The 250 `impossible` entries were not read one by one; `load_model` enforces totality.
- Read against: `scripts/drive-loop.sh` (header, plugin check, end block, pass loop stop paths), `design/M7.md` (model checker and teardown rows).
- The REPO.md Review checklist "Every diff" and "Scripts" items: no REPO.md field, state format, prompt or script changed. There is no section for `tests/**`.
- No UI, so no inspection ran.

## Required fixes

- [ ] tests/acceptance/test_drive_loop_model.py:479 - Make the stop end states read the sessions (and probe and driver calls) and their own stop text, so these transitions fail on these breaks:
  - fail-twice (`drive-loop.sh:838` `-ge 2` changed to `-ge 1`): sessions 2 at the base, 1 under the break.
  - driver-fails: driver calls 2, 1 under the break.
  - capped-twice (`:851` `>= 2` changed to `>= 1`): sessions 2, 1 under the break.
  - usage-cap-stuck (`:624` `>= 3` changed to `>= 1`): 4 probes, 2 under the break.
  - backlog-debug (forced-pick `skipped >= 2` changed to `>= 1`): sessions 2, 1 under the break.

  Give each stop cause its own `LOG` key and end state where the text differs. Add sessions 0 to `not-run`.
- [ ] tests/acceptance/test_drive_loop_model.py:324 - In `updated`:
  - Check that the `plugin-updated:` line names the file the state removed, recorded in `world.json`, in either spelling or the ` (.py or .sh)` form. This must fail when `drive-loop.sh:708` prints `drive-loop.sh` for `$missing`.
  - Check sessions: 1 for `pass1-*`, 0 for `between-*`. This must fail when `:728` becomes `(( n > 2 )) && plugin_updated && break` (2 sessions).
- [ ] tests/acceptance/test_drive_loop_model.py:338 - Check that `discovered-error` (and `discovered`) left sessions 2, the discover session plus pass 1. This must fail when `[[ $result == error ]] && passes=no` is added before `drive-loop.sh:691` (1 session).
- [ ] tests/acceptance/test_drive_loop_model.py:816 - Add `claim tests/acceptance/test_drive_loop_model.py:816` rows for "fails for another reason" and "names plugin.py" to the Mutation checks. Each needs a break that fails an assertion checking that claim. For example, the resolver-failure branch echoing `lock` instead of `plugin.py` must fail at 791 or 794.
- [ ] tests/acceptance/test_drive_loop_model.py:745 - Add a `claim tests/acceptance/test_drive_loop_model.py:745` row for "run once". The `from test_drive_loop import DriveLoopTest` break failing at 754 can serve as its failing assertion.

## Verdict

verdict: REQUEST_CHANGES
tip: c8a4e58b3a438931cc6e2273f23d985b5c0fc43b
text-only: no
