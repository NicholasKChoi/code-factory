# ENG-270 implementer report 5

- Ticket ENG-270, branch `eng-270-retire-wrappers`, tip `7112892dc9ddb8d8385dc51f775cf794408b881d`, base `origin/main` c4a1099df1b306d8d2d0c2dd2762187f0e46f759 (the `origin.commit` of both models).
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-270-retire-wrappers`.
- The checkout was created fresh, so there was no pre-call record and no own-commit check.

## Files touched

- `tests/acceptance/models/next.json`, `tests/acceptance/models/design-ahead.json` (new): total models, 36 and 55 transitions. Every state/input pair is covered by a transition or by a `*` transition.
- `tests/acceptance/test_next_model.py`, `tests/acceptance/test_design_ahead_model.py` (new): `ModelCase` classes, plus a test that the live `.sh` wrapper is gone.
- `scripts/next.py`, `scripts/design-ahead.py`: module docstring, `USAGE`, and every stderr prefix changed to the `.py` name. Arguments, stdout, and exit codes are unchanged.
- `scripts/next.sh`, `scripts/design-ahead.sh`: deleted.
- `scripts/drive-loop.sh`: the pick call is `python3 ".../next.py"`; `plugin_files` names `next.py`; the three log lines and the header name `next.py`.
- `scripts/merge-message.sh`, `scripts/pr.sh`: counter and stale-body path calls run `python3 .../next.py`; failure texts and header changed.
- `scripts/stale-body.sh`, `scripts/run-pass.py`, `scripts/open-pr.py`, `scripts/verdict.py`: text only (messages, docstrings).
- `agents/tech-lead.md`, `commands/manage.md`, `commands/upgrade.md`, `pipelines/milestone.md`, `references/manage/{drive,lean,merge,prs,questions}.md`: call lines are `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/<name>.py"` and the prose names the `.py`.
- Tests switched to the `.py`: `test_next.py`, `test_next_chat.py`, `test_next_state_reads.py`, `test_design_ahead.py`, `test_drive_loop.py`, `test_merge.py`, `test_merge_message.py`, `test_stale_body.py`, `test_allow_coverage.py`.
- New tests in `test_merge_message.py`, `test_pr.py`, and `test_run_pass.py` (listed under Tests).

## Tests run

- `scripts/test-parallel.sh` (full suite, before the last two commits): 104/104 modules passed. After the final tip I re-ran `test_pr`, `test_merge_message`, `test_design_ahead_model`, `test_next_model`, `test_modelcheck`, `test_load_budget`, `test_allow_coverage`, `test_allow`, `test_plugin`, `test_stale_body`, and `test_design_ahead`: all 11 passed.
- `bot/tests` unit suite: OK (66 skipped, no discord.py).
- `bash -n` and `shellcheck -S warning` on `drive-loop.sh`, `merge-message.sh`, `pr.sh`, `stale-body.sh`: clean. `py_compile` over `scripts/*.py` and `tests/acceptance/*.py`: clean. `scripts/migration-check.sh`: no output.
- Models, for both the `sh` impl (wrapper and its `.py` from the archive at the base) and the `py` impl: next 73 tests, design-ahead 121 tests, all pass.
- Invariants the models encode:
  - Every documented exit code appears: next 0, 1, 2; design-ahead 0, 1, 2, 3.
  - Every stderr line that names the script is a `{script}` pattern, so a leftover `.sh` prefix in the `.py` fails the `py` tests.
  - Three-line and four-line (`then:`) pick shapes, the `candidates` output, and the `report` counter.
  - `gaps` prints the newest spec-gate report only when no ticket report is newer.
  - design-ahead: `start`, `record`, `adopt` (including the lock hold, exit 3), and `commit` (`committed <sha>` and `nothing to commit`), all five refusals, and a state check after each transition.
- New unit tests:
  - `test_merge_message.py::test_the_counter_is_next_py_called_with_the_report_arguments`
  - `test_merge_message.py::test_a_failed_counter_names_next_py`
  - `test_pr.py::test_the_stale_body_path_is_next_py_called_with_the_report_arguments`
  - `test_pr.py::test_an_unsaved_body_names_next_py_and_its_exit`
  - `test_run_pass.py::test_report_launches_run_next_py_of_the_plugin_copy`
  - `test_run_pass.py::test_a_report_path_missing_is_named_by_next_py`
  - All run in a copied plugin dir with a recording `next.py` stub and no `next.sh`.
- No acceptance spec file was added or edited beyond the unit-style acceptance tests above. `commands.acceptanceSetup` is empty, and each file was run alone with `python3 -m unittest discover -s tests/acceptance -p <file>`.

## Pre-existing tests edited

- Every edit changes only a path, a stub name, or message text (item 4).
- `test_next.py`, `test_next_chat.py`, `test_next_state_reads.py`, `test_merge.py`, `test_design_ahead.py`: `scripts/next.sh` and `scripts/design-ahead.sh` became the `.py` (all `run` calls).
- `test_drive_loop.py`:
  - Log assertions at lines 433, 434, 463, 468, 493, 518, 1262, and 1573 now name `next.py`.
  - Docstrings and comments name `next.py`.
  - `LITERAL` has `next.py`.
  - `test_only_an_end_whose_release_fails_waits_for_the_lease` uses a `next.py` row.
  - Line 434 gained the full `despite next.py pick run` text (the same assertion, longer text).
- `test_merge_message.py::PrepareFailureTest.full_device_body`: the stub is `next.py`, written as `print(<path>)` because it is now run by python3.
- `test_stale_body.py:133`: expects `next.py exit 1`. The old-log fixture at line 153 stays `next.sh exit 1`, which shows that `check` still counts an old-form line.
- `test_allow_coverage.py`: the prompt-line fixture is `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/next.py`.
- Drive-end, automerge, control, and run-pass fixture log lines keep the `next.sh` form: they stand for old logs, and `drive-end.py` `NOT_RUN` already accepts both. `drive-end.py` has no edit.
- Rule that allowed each edit: Scope item 3 (tests) and item 4 (messages).

## Doc claims

- `scripts/next.py` docstring: "Callers run it as `python3 scripts/next.py`." The prompts and shell callers now call it that way (`commands/manage.md`, `scripts/drive-loop.sh`).
- `scripts/design-ahead.py` docstring: "Callers run it as `python3 scripts/design-ahead.py`." The same holds for `pipelines/milestone.md`.
- All other changed sentences are the same text with `next.sh` or `design-ahead.sh` replaced by the `.py` name (`git diff`).
- Readers of the three drive-loop log lines: `drive-end.py` `NOT_RUN` already accepts `next\.(?:sh|py)`. A grep of `scripts`, `bot`, and `hooks` found no other reader of the lines `not run`, `skipped next`, or `two passes in a row`. Readers of the unsaved text (`stale-body.sh`, `automerge.py`, `gate.py`, `verdict.py`) match `unsaved` or the exit number, not the script name.

## Pinned outputs

- None pinned from the engine beyond the models. The models pin what both impls print, for example `pick: merge`, `then: continue` for `#5 unconsidered`, and `held design-ahead M2 phase starting`.

## Mutation checks

`at 7112892dc9ddb8d8385dc51f775cf794408b881d 1a2bcf5f199ab71a`

The breaks ran in `mutate-ENG-270` (`checkout.sh scratch` of the branch). No provisioning was needed (stdlib only, no codegen). Each break was reset with `git checkout --` and `git diff --exit-code`.

- `tree-record.sh` of the task checkout before the scratch and after removing it: clean listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times (match).
- I made two later commits to the task branch and re-synced the scratch with `git fetch` and `git reset --hard`. The hash is of the diff against HEAD, so it stayed the same.
- A test I removed: the `assertFalse(exists(next.sh))` setup check in `test_merge_message` and `test_pr`. A copy dir built from two files cannot hold `next.sh`, so no break could fail it.
- Bug found in my own test and fixed: `test_pr` left a stale copy dir when a row failed, so the next row errored (`makedirs` without `exist_ok`).
- Weak state found and rewritten: the design-ahead model's adopted state ignored the lane record, so dropping `os.remove` in `adopt` passed. I split it into `adopted` and `adopted-recorded`.

| item | break | alternative or note | failing line |
|------|-------|---------------------|--------------|
| tests/acceptance/test_design_ahead.py:93 | `design-ahead.py` usage `return 2` to `return 0` | | tests/acceptance/test_design_ahead.py:93 |
| tests/acceptance/test_design_ahead.py:94 | `design-ahead.py` no-project-dir `return 2` to `return 0` | | tests/acceptance/test_design_ahead.py:94 |
| tests/acceptance/test_design_ahead_model.py:222 | add `scripts/design-ahead.sh` | claim: the wrapper is deleted | tests/acceptance/test_design_ahead_model.py:223 |
| tests/acceptance/test_design_ahead_model.py:223 | add `scripts/design-ahead.sh` | | tests/acceptance/test_design_ahead_model.py:223 |
| claim tests/acceptance/test_design_ahead_model.py:222 the live design-ahead.sh is gone | add `scripts/design-ahead.sh` | | tests/acceptance/test_design_ahead_model.py:223 |
| tests/acceptance/test_drive_loop.py:433 | `drive-loop.sh` `skipped next.py pick` to `next.sh` | | tests/acceptance/test_drive_loop.py:433 |
| tests/acceptance/test_drive_loop.py:434 | `despite next.py pick` to `next.sh` | | tests/acceptance/test_drive_loop.py:434 |
| tests/acceptance/test_drive_loop.py:463 | `skipped next.py pick` to `next.sh` | | tests/acceptance/test_drive_loop.py:463 |
| tests/acceptance/test_drive_loop.py:468 | `not run: next.py pick` to `next.sh` | | tests/acceptance/test_drive_loop.py:468 |
| tests/acceptance/test_drive_loop.py:493 | `not run: next.py pick` to `next.sh` | | tests/acceptance/test_drive_loop.py:493 |
| tests/acceptance/test_drive_loop.py:518 | log a `skipped next.py pick` line before the forced check, so it logs when unforced | | tests/acceptance/test_drive_loop.py:518 |
| tests/acceptance/test_drive_loop.py:1262 | `skipped next.py pick` to `next.sh` | | tests/acceptance/test_drive_loop.py:1262 |
| tests/acceptance/test_drive_loop.py:1573 | same unforced skipped-line break | | tests/acceptance/test_drive_loop.py:1573 |
| tests/acceptance/test_merge_message.py:340 | see its claim rows | | tests/acceptance/test_merge_message.py:343 |
| claim tests/acceptance/test_merge_message.py:340 the counter is next.py | `merge-message.sh` call `next.py` to `next.sh` | | tests/acceptance/test_merge_message.py:343 |
| claim tests/acceptance/test_merge_message.py:340 it is called with the report arguments | `merge-body` to `merge-bod` | | tests/acceptance/test_merge_message.py:345 |
| tests/acceptance/test_merge_message.py:343 | call `next.py` to `next.sh` | | tests/acceptance/test_merge_message.py:343 |
| tests/acceptance/test_merge_message.py:345 | `merge-body` to `merge-bod` | | tests/acceptance/test_merge_message.py:345 |
| tests/acceptance/test_merge_message.py:346 | body written to `"$path.bak"` | | tests/acceptance/test_merge_message.py:346 |
| tests/acceptance/test_merge_message.py:348 | see its claim rows | | tests/acceptance/test_merge_message.py:354 |
| claim tests/acceptance/test_merge_message.py:348 a failed counter names next.py | `next.py exited` to `next.sh exited` | | tests/acceptance/test_merge_message.py:354 |
| tests/acceptance/test_merge_message.py:350 | `next.py printed no path` to `next.sh printed no path` (the second row) | | tests/acceptance/test_merge_message.py:354 |
| tests/acceptance/test_merge_message.py:354 | `next.py exited` to `next.sh exited` | | tests/acceptance/test_merge_message.py:354 |
| tests/acceptance/test_next.py:484 | `next.py` missing-project `sys.exit(1)` to `2` | | tests/acceptance/test_next.py:484 |
| tests/acceptance/test_next.py:485 | no-project-dir `sys.exit(2)` to `1` | | tests/acceptance/test_next.py:485 |
| tests/acceptance/test_next_model.py:192 | add `scripts/next.sh` | | tests/acceptance/test_next_model.py:193 |
| tests/acceptance/test_next_model.py:193 | add `scripts/next.sh` | | tests/acceptance/test_next_model.py:193 |
| claim tests/acceptance/test_next_model.py:192 the live wrapper is gone | add `scripts/next.sh` | | tests/acceptance/test_next_model.py:193 |
| tests/acceptance/test_pr.py:177 | see its claim rows | | tests/acceptance/test_pr.py:182 |
| claim tests/acceptance/test_pr.py:177 the stale-body path is next.py | `pr.sh` call to `next.sh` | | tests/acceptance/test_pr.py:182 |
| claim tests/acceptance/test_pr.py:177 it is called with the report arguments | `stale-body` to `stale-bod` | | tests/acceptance/test_pr.py:184 |
| tests/acceptance/test_pr.py:182 | `pr.sh` call to `next.sh` | | tests/acceptance/test_pr.py:182 |
| tests/acceptance/test_pr.py:184 | `stale-body` to `stale-bod` | | tests/acceptance/test_pr.py:184 |
| tests/acceptance/test_pr.py:186 | see its claim rows | | tests/acceptance/test_pr.py:192 |
| claim tests/acceptance/test_pr.py:186 an unsaved body names next.py | `(next.py exit` to `(next.sh exit` | | tests/acceptance/test_pr.py:192 |
| claim tests/acceptance/test_pr.py:186 and its exit | drop `[[ -z $path ]]` (the exit-0 no-path row) | | tests/acceptance/test_pr.py:192 |
| tests/acceptance/test_pr.py:189 | drop `[[ -z $path ]]` (the `code=0` row) | | tests/acceptance/test_pr.py:192 |
| tests/acceptance/test_pr.py:192 | `(next.py exit` to `(next.sh exit` | | tests/acceptance/test_pr.py:192 |
| tests/acceptance/test_pr.py:194 | write a stale-body file before `exit 4` | | tests/acceptance/test_pr.py:194 |
| tests/acceptance/test_run_pass.py:883 | see its claim rows | | tests/acceptance/test_run_pass.py:893 |
| claim tests/acceptance/test_run_pass.py:883 report launches run next.py | `run-pass.py` `script("next", ...)` to `script("nextx", ...)` | | tests/acceptance/test_run_pass.py:893 |
| claim tests/acceptance/test_run_pass.py:883 of the plugin copy | add `scripts/next.sh` (the copy then holds it) | | tests/acceptance/test_run_pass.py:889 |
| tests/acceptance/test_run_pass.py:889 | add `scripts/next.sh` | | tests/acceptance/test_run_pass.py:889 |
| tests/acceptance/test_run_pass.py:893 | `script("next", ...)` to `script("nextx", ...)` | | tests/acceptance/test_run_pass.py:893 |
| tests/acceptance/test_run_pass.py:894 | the `"2"` count argument to `"3"` | | tests/acceptance/test_run_pass.py:894 |
| tests/acceptance/test_run_pass.py:896 | see its claim row | | tests/acceptance/test_run_pass.py:902 |
| claim tests/acceptance/test_run_pass.py:896 a missing report path is named by next.py | `DriverError(f"next.py report` to `next.sh report` | | tests/acceptance/test_run_pass.py:902 |
| tests/acceptance/test_run_pass.py:902 | same break | | tests/acceptance/test_run_pass.py:902 |
| tests/acceptance/test_stale_body.py:133 | `stale-body.sh` `(next.py exit %s)` to `next.sh` | | tests/acceptance/test_stale_body.py:133 |

Model breaks (the JSON files are not itemised by `mutation-items.sh`; each break was run against the `py` impl, and each failing test is the transition named):

| model break | failing tests |
|-------------|---------------|
| each of the 7 `"next.py: ` prefixes to `next.sh:` | `test_py_missing_project`, `test_py_unknown_subcommand`, `test_py_bad_id` and `test_py_empty_agent`, `test_py_bad_agent`, `test_py_bad_count`, `test_py_bad_graph_candidates`, and the `bad_checkpoint`, `bad_graph`, and `bad_risk` pick and lean tests |
| `USAGE` to `next.sh` | `test_py_no_args`, `test_py_empty_project`, `test_py_wrong_count` |
| each of the 3 `"design-ahead.py: ` prefixes to `.sh` | `test_py_bad_step`, `test_py_missing_project`, and the `commit` and `start` failures of the exit-1 states |
| `USAGE` of design-ahead to `.sh` | `test_py_no_args`, `test_py_unknown_subcommand`, `test_py_wrong_count` |
| `next.py` drop the `then:` line | `test_py_mergeable_pick`, `test_py_mergeable_lean` |
| `next.py` report number `+ 1` to `+ 2` | `test_py_report_existing`, `test_py_report_count`, `test_py_report_fresh` |
| `next.py` gaps ignores `awaits_gate` | `test_py_gaps_superseded` |
| `design-ahead.py` `record` writes nothing | `test_py_delivery_record` |
| `design-ahead.py` `adopt` keeps the record | `test_py_recorded_adopt`, `test_py_committed_adopt`, `test_py_adopted_recorded_adopt` |
| `design-ahead.py` `adopt` skips the checkpoint write | `test_py_recorded_adopt`, `test_py_committed_adopt` |
| `design-ahead.py` `commit` always commits | `test_py_committed_commit`, `test_py_foreign_record_commit` |
| `design-ahead.py` `adopt` ignores a held lock | `test_py_held_adopt` |

The criteria-choice alternatives are covered by the break to the `.sh` prefix on each `{script}` message.

## Codegen, build, lint

- Codegen and build are not set in `REPO.md`.
- Lint pieces run individually: `bash -n`, `shellcheck`, `py_compile`, the two prompt tests (`test_allow_coverage`, `test_load_budget`), and `scripts/migration-check.sh`. The `commands.lint` chain itself was not run through `run.sh`.
- `commands.unit` (`bot/tests`) passed.

## Invariant check

- Rules agree across agents: `grep next.sh|design-ahead.sh` over `agents/ commands/ pipelines/ references/ docs/ README.md templates/ bot/ hooks/ scripts/` finds nothing outside the frozen `migrations/019-design-ahead.md`.
- Merging stays gated: no script change adds a `gh pr` step.
- Plugin paths stay portable: every edited call line keeps `${CLAUDE_PLUGIN_ROOT}` (`$plugin_root` and `$here` in shell).

## Unverified assumptions

- None added. The ticket's assumption (the `sh` impl runs the wrapper from the archive) held: both `sh` suites pass.
- The `next` model does not drive the `wait` pick (it needs `bot/board.py`, which the archive lacks). The checked board-dependent rules stay in `test_next*.py`.

## Defects fixed

- None in pre-existing code beyond the renames. Found in my own tests: `test_pr` stale-copy error, the adopted state's weak predicate, and the vacuous setup check (all fixed above).

## Out-of-scope findings

- None.

## Verdict
verdict: needs_review
tip: 7112892dc9ddb8d8385dc51f775cf794408b881d
