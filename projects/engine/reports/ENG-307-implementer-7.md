# ENG-307 implementer 7 (rework 1)

- Ticket ENG-307, branch `eng-307-drive-loop-model`, tip `dee30ce1150e4a3a0d353392c557047757dedf34`, checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-307-drive-loop-model`.
- Two commits on top of `c8a4e58`: `d57d5bb` (stop, updated, discovery end states) and `dee30ce` (updated reads pass lines). The branch had no `origin/eng-307-drive-loop-model` ref, so no own-commit check applied. The checkout was reused as it stood (tip unchanged by `checkout.sh`).

## Files touched

- `tests/acceptance/test_drive_loop_model.py`: only file changed in this pass. New `LOG` keys `pass_failed`, `context_capped`, `forced_twice`, `usage_stuck`, `discovery_failed`; table `STOPS` (start world -> its stop line and the stub calls before it); helpers `names_removed`, `stopped_as`, `sessions_as`; `World.count`; `snap` also reads `removed`, `probes`, `driver`; `end_kind` uses them; `removes_after_acquire` and the `pass1-*` worlds record `removed` in `world.json`; `restarted*` now needs prompts to be non-empty. The model JSON is unchanged: each transition still ends in the same end-state ids (the stop-specific checks key on the start world's recorded `name`, and a synthesized world has no name and is not checked).

## Rework checklist

- [x] Stop end states: `STOPS` gives fail-twice sessions 2, noplugin-pass sessions 1, driver-fails driver calls 2, capped-twice sessions 2, backlog-debug sessions 2, usage-cap-stuck probes 4 and sessions 0, discovery-noplugin sessions 1, proxy-refused sessions 1, each with its own stop line; `not-run` needs sessions 0.
- [x] `updated`: the `plugin-updated:` line must name the file in `world.json` `removed` (either spelling or the `(.py or .sh)` form), sessions 1 for `pass1-*` and 0 for `between-*`, and the same number of `pass N:` lines. The pass-line count is needed because with a guard removed, pass 2 logs an error and counts no session, so the session count alone cannot catch the `(( n > 2 ))` break for `pass1-guard`.
- [x] `discovered` and `discovered-error` need sessions 2.
- [x] Claim rows for the resolver-failure test (816 before, 869 now), below.
- [x] Claim row "run once" for the discovery test (745 before, 798 now), below.

## Tests run

- `python3 -m unittest test_drive_loop_model test_drive_loop test_modelcheck test_ci_shard` (in `tests/acceptance`): 205 tests OK. Model transitions alone: 70 tests OK on the live `.sh`.
- `commands.lint`: exit 0 (`bash -n`, `py_compile`, shellcheck, allow-coverage, load-budget, migration-check).
- No codegen or build command is set; `commands.unit` (bot tests) untouched by this change and not run.
- No acceptance spec file added (the model test is the ticket's own).

## Doc claims

- `names_removed` docstring: "Whether the plugin-updated line names the file the world removed, in either spelling, and no pass ran after the removal (pass 1's own, or none when the removal came before it)." True: `names_removed`.
- `sessions_as` docstring: "Sessions an end state of a started world holds (a synthesized world has no name and is not checked)." True: `sessions_as`.
- `STOPS` comment: "The stop a start world ends in: its own log line, and the stub calls made before it (sessions, driver calls, usage probes), so a stop that comes one occurrence early or late fails the end state." True: `stopped_as`.

## Mutation checks

`at dee30ce1150e4a3a0d353392c557047757dedf34 4ddcce6fa8648b0e`

Ran in the `mutate-307b` scratch (`checkout.sh scratch ... mutate-307b eng-307-drive-loop-model eng-307-drive-loop-model`; the scratch was recreated once after the second commit). No provisioning was needed (no install, no codegen). `tree-record.sh` of the task checkout before the scratch: no status listing, hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`; after removing the scratch: no listing, the same hash. Each break was reset with `git checkout -- .` and `git diff --exit-code`. Rows for tests whose text did not change are carried from `ENG-307-implementer-5.md` with every model-file line shifted by +53; their breaks ran at `c8a4e58` and the code under each is unchanged. The new breaks of this pass (below the table) ran at the final tip, except the first four loop breaks, which ran at `d57d5bb` and fail on a check no later commit changed.

| item | break | alternative | failing line |
|---|---|---|---|
| tests/acceptance/test_drive_loop_model.py:617 | `hold_manager` runs `lock.sh status` in place of `acquire` | | tests/acceptance/test_drive_loop_model.py:617 |
| tests/acceptance/test_drive_loop_model.py:758 | `exits` rewritten to `[0,1]` and every exit-2 transition to exit 1 | | tests/acceptance/test_drive_loop_model.py:760 |
| claim tests/acceptance/test_drive_loop_model.py:758 every exit | modelcheck.py `_check` of "exit code used by no transition" removed and every exit-2 transition made exit 1 | | tests/acceptance/test_drive_loop_model.py:762 |
| tests/acceptance/test_drive_loop_model.py:760 | `exits` `[0,1]`, exit-2 transitions to exit 1 | | tests/acceptance/test_drive_loop_model.py:760 |
| tests/acceptance/test_drive_loop_model.py:762 | modelcheck.py used-exit check removed, exit-2 transitions to exit 1 | | tests/acceptance/test_drive_loop_model.py:762 |
| tests/acceptance/test_drive_loop_model.py:764 | a transition's stderr pattern `^bash ` | the rejected alternative: a pattern that names the interpreter | tests/acceptance/test_drive_loop_model.py:769 |
| claim tests/acceptance/test_drive_loop_model.py:764 interpreter | stderr pattern `^python3 ` | | tests/acceptance/test_drive_loop_model.py:769 |
| claim tests/acceptance/test_drive_loop_model.py:764 one script extension | stderr pattern `^x.sh `, and `^x\\.py ` | one extension pinned | tests/acceptance/test_drive_loop_model.py:769 |
| tests/acceptance/test_drive_loop_model.py:767 | every transition's stdout and stderr lists emptied | | tests/acceptance/test_drive_loop_model.py:767 |
| tests/acceptance/test_drive_loop_model.py:769 | stderr pattern `^bash ` (also python3, `.sh`, `.py`: four breaks) | | tests/acceptance/test_drive_loop_model.py:769 |
| tests/acceptance/test_drive_loop_model.py:771 | `LOG["not_run"]` made `next\.sh` only | the `.sh`-only spelling | tests/acceptance/test_drive_loop_model.py:783 |
| claim tests/acceptance/test_drive_loop_model.py:771 both spellings | `LOG["refused"]` `allow\.py` only | the `.py`-only spelling | tests/acceptance/test_drive_loop_model.py:783 |
| tests/acceptance/test_drive_loop_model.py:782 | `LOG["discovery_due_failed"]` `discovery\.sh` only (row key discovery_due_failed, ext py) | | tests/acceptance/test_drive_loop_model.py:783 |
| tests/acceptance/test_drive_loop_model.py:783 | `LOG["install"]` made `\S+\.sh` (row install, ext py) and `LOG["updated"]` the same (row updated, ext py) | | tests/acceptance/test_drive_loop_model.py:783 |
| tests/acceptance/test_drive_loop_model.py:785 | `World.checked` raise replaced by `pass` | | tests/acceptance/test_drive_loop_model.py:795 |
| claim tests/acceptance/test_drive_loop_model.py:785 the stub is first on PATH and fails the run | `PATH` of the checked env set to `/nonexistent` | | tests/acceptance/test_drive_loop_model.py:789 |
| tests/acceptance/test_drive_loop_model.py:789 | `PATH` `/nonexistent` | | tests/acceptance/test_drive_loop_model.py:789 |
| tests/acceptance/test_drive_loop_model.py:791 | `install_shims` writes a `gh` that only exits 99 | | tests/acceptance/test_drive_loop_model.py:791 |
| tests/acceptance/test_drive_loop_model.py:792 | `World` initial `name` `"x"` | | tests/acceptance/test_drive_loop_model.py:792 |
| tests/acceptance/test_drive_loop_model.py:795 | `World.checked` raise replaced by `pass` | | tests/acceptance/test_drive_loop_model.py:795 |
| tests/acceptance/test_drive_loop_model.py:798 | `from test_drive_loop import DriveLoopTest` added to the model test | the import the ticket forbids | tests/acceptance/test_drive_loop_model.py:807 |
| claim tests/acceptance/test_drive_loop_model.py:798 run once | `from test_drive_loop import DriveLoopTest` added at line 20 of the model test (ran in `mutate-307b`): the listed ids hold `test_cost_totals` twice | the import the ticket forbids | tests/acceptance/test_drive_loop_model.py:807 |
| tests/acceptance/test_drive_loop_model.py:807 | same import | | tests/acceptance/test_drive_loop_model.py:807 |
| tests/acceptance/test_drive_loop_model.py:812 | `Holder` code without its `flock` | | tests/acceptance/test_drive_loop_model.py:817 |
| claim tests/acceptance/test_drive_loop_model.py:812 holds its lock | `Holder` code without its `flock` | | tests/acceptance/test_drive_loop_model.py:817 |
| claim tests/acceptance/test_drive_loop_model.py:812 until it is stopped | `Holder.stop` body replaced by `pass` | | tests/acceptance/test_drive_loop_model.py:821 |
| tests/acceptance/test_drive_loop_model.py:817 | `Holder` code without its `flock` | | tests/acceptance/test_drive_loop_model.py:817 |
| tests/acceptance/test_drive_loop_model.py:819 | `_alive` returns False | | tests/acceptance/test_drive_loop_model.py:819 |
| tests/acceptance/test_drive_loop_model.py:821 | `Holder.stop` body replaced by `pass` (the holder lives at most 30 s) | | tests/acceptance/test_drive_loop_model.py:821 |
| tests/acceptance/test_drive_loop_model.py:838 | drive-loop.sh install-incomplete exit 1 changed to exit 3 | | tests/acceptance/test_drive_loop_model.py:838 |
| tests/acceptance/test_drive_loop_model.py:840 | drive-loop.sh `echo "$log"` before the stderr line removed | | tests/acceptance/test_drive_loop_model.py:840 |
| tests/acceptance/test_drive_loop_model.py:843 | log text `stopped: the plugin install is incomplete` changed to `stopped: install broken` | | tests/acceptance/test_drive_loop_model.py:843 |
| tests/acceptance/test_drive_loop_model.py:844 | log line prints `x.sh` for `$missing` | | tests/acceptance/test_drive_loop_model.py:844 |
| tests/acceptance/test_drive_loop_model.py:846 | stderr text changed to `install broken: $missing` | | tests/acceptance/test_drive_loop_model.py:846 |
| tests/acceptance/test_drive_loop_model.py:847 | stderr line prints `x.sh` for `$missing` | | tests/acceptance/test_drive_loop_model.py:847 |
| tests/acceptance/test_drive_loop_model.py:848 | the flock file created before the plugin check (start check "after the locks") | | tests/acceptance/test_drive_loop_model.py:848 |
| tests/acceptance/test_drive_loop_model.py:849 | `lock.sh acquire` run before the plugin check | | tests/acceptance/test_drive_loop_model.py:849 |
| tests/acceptance/test_drive_loop_model.py:850 | the claude stub called before the plugin check | | tests/acceptance/test_drive_loop_model.py:850 |
| tests/acceptance/test_drive_loop_model.py:851 | a drive request written before the plugin check | | tests/acceptance/test_drive_loop_model.py:851 |
| tests/acceptance/test_drive_loop_model.py:853 | the plugin check moved after the `code-repo` call | the rejected alternative: check after `code-repo` | tests/acceptance/test_drive_loop_model.py:838 |
| claim tests/acceptance/test_drive_loop_model.py:853 each file of the set | `plugin_files` array renamed in drive-loop.sh so the test reads none | | tests/acceptance/test_drive_loop_model.py:856 |
| tests/acceptance/test_drive_loop_model.py:856 | `plugin_files=(` renamed `plugins_files=(` | | tests/acceptance/test_drive_loop_model.py:856 |
| tests/acceptance/test_drive_loop_model.py:860 | row code-repo.sh: loop skips it | | tests/acceptance/test_drive_loop_model.py:838 |
| claim tests/acceptance/test_drive_loop_model.py:860 row next.sh | loop skips next.sh | | tests/acceptance/test_drive_loop_model.py:843 |
| claim tests/acceptance/test_drive_loop_model.py:860 row discovery.sh | loop skips discovery.sh | | tests/acceptance/test_drive_loop_model.py:843 |
| claim tests/acceptance/test_drive_loop_model.py:860 row usage-cap.py | loop skips usage-cap.py | | tests/acceptance/test_drive_loop_model.py:838 |
| claim tests/acceptance/test_drive_loop_model.py:860 row run-pass.py | loop skips run-pass.py | | tests/acceptance/test_drive_loop_model.py:843 |
| claim tests/acceptance/test_drive_loop_model.py:860 row plugin.py | loop skips plugin.py and ignores a failed resolver | | tests/acceptance/test_drive_loop_model.py:840 |
| claim tests/acceptance/test_drive_loop_model.py:860 row lock | resolver skips `lock` | | tests/acceptance/test_drive_loop_model.py:840 |
| claim tests/acceptance/test_drive_loop_model.py:860 row agent-cap-guard | resolver skips it | | tests/acceptance/test_drive_loop_model.py:843 |
| claim tests/acceptance/test_drive_loop_model.py:860 row agent-foreground-guard | resolver skips it | | tests/acceptance/test_drive_loop_model.py:843 |
| claim tests/acceptance/test_drive_loop_model.py:860 row agent-phase | resolver skips it | | tests/acceptance/test_drive_loop_model.py:843 |
| tests/acceptance/test_drive_loop_model.py:864 | `ghost.sh` added to `plugin_files` | | tests/acceptance/test_drive_loop_model.py:864 |
| tests/acceptance/test_drive_loop_model.py:867 | each row break above; the failing assertion is the one in `assert_stopped` | | tests/acceptance/test_drive_loop_model.py:838 |
| tests/acceptance/test_drive_loop_model.py:869 | resolver failure no longer reported (`|| return 1`) | | tests/acceptance/test_drive_loop_model.py:840 |
| claim tests/acceptance/test_drive_loop_model.py:869 fails for another reason | drive-loop.sh:180 (the `(( rc == 0 )) \|\| { echo plugin.py; ... }` line) replaced by `true`, so a resolver that exits non-zero is no failure: the loop starts (ran in `mutate-307b`) | the failure treated as none | tests/acceptance/test_drive_loop_model.py:838 |
| claim tests/acceptance/test_drive_loop_model.py:869 names plugin.py | drive-loop.sh:180 `echo plugin.py` changed to `echo lock` (ran in `mutate-307b`: "'plugin.py' not found in 'lock'") | a different name echoed | tests/acceptance/test_drive_loop_model.py:844 |
| tests/acceptance/test_drive_loop_model.py:871 | resolver failure no longer reported (`|| return 1`) | | tests/acceptance/test_drive_loop_model.py:840 |
| tests/acceptance/test_drive_loop_model.py:881 | the first state's pass removes nothing | | tests/acceptance/test_drive_loop_model.py:886 |
| claim tests/acceptance/test_drive_loop_model.py:881 live scripts untouched | a stray file written into the live `scripts/` | | tests/acceptance/test_drive_loop_model.py:890 |
| claim tests/acceptance/test_drive_loop_model.py:881 cached extraction untouched | a stray file written into the `old_scripts` directory | | tests/acceptance/test_drive_loop_model.py:891 |
| tests/acceptance/test_drive_loop_model.py:886 | the first run's pass removes nothing | | tests/acceptance/test_drive_loop_model.py:886 |
| tests/acceptance/test_drive_loop_model.py:887 | both runs share one plugin copy directory (no copy per run) | the rejected alternative: a shared directory | tests/acceptance/test_drive_loop_model.py:887 |
| tests/acceptance/test_drive_loop_model.py:888 | the second state removes `agent-phase.sh` instead of the cap guard | | tests/acceptance/test_drive_loop_model.py:888 |
| tests/acceptance/test_drive_loop_model.py:889 | the first state also removes the cap guard | | tests/acceptance/test_drive_loop_model.py:889 |
| tests/acceptance/test_drive_loop_model.py:890 | a stray file written into the live `scripts/` | | tests/acceptance/test_drive_loop_model.py:890 |
| tests/acceptance/test_drive_loop_model.py:891 | a stray file written into the `old_scripts` directory | | tests/acceptance/test_drive_loop_model.py:891 |
| tests/acceptance/test_modelcheck.py:370 | `_run_transition` ignores the hook (`run = path`) | the rejected alternative: the default path run | tests/acceptance/test_modelcheck.py:395 |
| claim tests/acceptance/test_modelcheck.py:370 runs the file its builder wrote | hook called before the builder (result computed first, used for the run) | path resolved before the builder | tests/acceptance/test_modelcheck.py:400 |
| claim tests/acceptance/test_modelcheck.py:370 for both impls | hook ignored for `py` only; and for `sh` only | | tests/acceptance/test_modelcheck.py:400 |
| tests/acceptance/test_modelcheck.py:394 | `{script}` basename taken of the default path, not the path run | | tests/acceptance/test_modelcheck.py:394 |
| tests/acceptance/test_modelcheck.py:395 | hook ignored | | tests/acceptance/test_modelcheck.py:395 |
| tests/acceptance/test_modelcheck.py:400 | hook ignored for `py`, for `sh`, and called before the builder | | tests/acceptance/test_modelcheck.py:400 |

Breaks of the loop this pass's end-state checks catch (generated transition tests, run in `mutate-307b`; each failed on the transition's own `is_<to> is false after the input` check in `modelcheck.py`, with a sessions, driver, probe, name, or pass-line count the base satisfies and the break does not):

| break (drive-loop.sh) | transition | failing check |
|---|---|---|
| `:838` `$failed -ge 2` to `-ge 1` | `start-fail-twice` (sessions 1, not 2), `start-driver-fails` (driver calls 1, not 2) | `is_stopped_queued is false` |
| `:851` `capped >= 2` to `>= 1` | `start-capped-twice` (sessions 1, not 2) | `is_stopped is false` |
| `:624` `usage_waits >= 3` to `>= 1` | `start-usage-cap-stuck` (probes 2, not 4) | `is_stopped is false` |
| `:862` `skipped >= 2` to `>= 1` | `start-backlog-debug` (sessions 1, not 2) | `is_stopped is false` |
| `:708` prints `drive-loop.sh` for `$missing` | `updated-pass1-next`, `updated-pass1-guard` (and `updated-between-guard`) | `is_updated is false` |
| `:728` `plugin_updated && break` to `(( n > 2 )) && plugin_updated && break` | `updated-pass1-self`, `updated-pass1-next`, `updated-pass1-guard` | `is_updated is false` |
| `[[ $result == error ]] && passes=no` inserted before `:691` | `start-discovery-error` (sessions 1, not 2) | `is_discovered_error is false` |

## Codegen, build, lint

No codegen or build command is set. `commands.lint`: exit 0.

## Invariant check

Merging stays gated: no script changed; the `gh` stub still fails any run that calls it. No other invariant covers `tests/acceptance/**`.

## Unverified assumptions

None added.

## Defects fixed in code this ticket adds or changes

- The `updated`, `stopped*`, `not-run`, and `discovered*` end states accepted any matching line without reading how far the loop got; they now read the stub calls and their own text (the findings above).
- `restarted*` passed with no prompts (`all()` over an empty list); it now needs prompts.

## Out-of-scope findings

None.

## Verdict

verdict: needs_review
tip: dee30ce1150e4a3a0d353392c557047757dedf34
