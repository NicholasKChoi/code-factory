# ENG-255 review 6

- Branch `eng-255-model-gate-skip-runlog-scripts`, tip 3559cee63f10571df95bd6cf2789f99b73a3f043, base `origin/main` (3ddccee). Full review, risk high.
- Scratch: `worktrees/review-eng-255-model-gate-skip-runlog-scripts`.

## Blocking findings

- tests/acceptance/test_gate_skip.py:89 - test - `test_each_reason_in_order` says it checks the rule order, and criterion 5 says "A test fails if a rule is skipped, reordered", but no row can catch rules 2 (`spec-added`) and 3 (`criteria`) swapping. The `spec-added` row (line 93) uses `PLAIN` criteria, so rule 3 never holds there. The `criteria` row (line 94) changes only `src/a.py`, so rule 2 never holds there. No other test in the file has a diff with a spec and a spec-asking criterion together (NeverSkipTest, BranchTipTest, and FailTowardRunTest all use `PLAIN`, or a code-only diff for the criteria rows). The mutation record's claim row for "in order" lists only G11 and G15. Every other neighboring pair of rules is pinned by some row (1/2, 3/4, 4/5, 5/6, 6/7, 7/8). - Swapping these two rules changes the logged reason in both callers, and the ticket names reordering as a failure the tests must catch. - Direction: in the `spec-added` row at line 93, give the task criteria that also ask for a spec: `{"risk": "low", "criteria": ["- [ ] An acceptance test covers the widget."] + PLAIN}`. It fails on this break in `scripts/gate-skip.py:166-169`: move the rule 3 check (lines 168-169) above the rule 2 check (lines 166-167). The precondition is that both rules hold: the diff holds `tests/acceptance/test_widget.py` and a criterion holds the phrase. Before the break the row prints `acceptance: run spec-added`; after it, `acceptance: run criteria`. Add that break to the Mutation checks as a claim row for `test_gate_skip.py:89` "in order".

## Acceptance criteria

1. model.py table, frontmatter fallback, unknown risk: pass. `TableTest` (test_model.py:44-79) covers every cell, the ticket new/mechanical/other cells, the `bogus`/""/`LOW` risks, and the frontmatter agents. `test_an_agent_without_a_file_or_a_model_line_is_sonnet` covers the fallback. Code: model.py:173-189.
2. model.py flags: pass. `FlagTest` (test_model.py:97-125); parse_args at model.py:198-228.
3. REPO.md `models` forms and override: pass. `OverrideTest` covers both forms, the tier map, flagged launches (`--text-delta`, `--bounce`, `--respec other`), unlisted tiers and agents, the frontmatter override, malformed forms, and a missing REPO.md.
4. Driver model choice unchanged: pass. `choose_model` maps `mechanical_only` to `mechanical` or `other` (run-pass.py:177-182). The `ModelTableTest` hunk is not in the diff. The `models` parse error path is unchanged (`read_config` still uses `parse_models`). Tech-lead always gets `table=r["tl_model"]`, which `fast_path` makes sure is sonnet or opus (run-pass.py:1050), so the new tech-lead table branch is never reached with an empty table.
5. gate-skip reasons in order: **fail**. Each reason has a row, but swapping rules 2 and 3 is not caught (Blocking finding).
6. Never-skip for a spec: pass. `NeverSkipTest.test_a_spec_or_a_spec_criterion_runs_for_low_and_chore`.
7. Fails toward run, exit 2 inputs: pass. `FailTowardRunTest` covers mixed and empty diffs, deleted and renamed specs (`--no-renames`, gate-skip.py:115), and every exit-2 input.
8. branchTip, not HEAD: pass. `BranchTipTest` swaps head and tip; the diff is `base...tip` at gate-skip.py:115.
9. Harness without a path token, substring rule 3: pass. `UnparsableHarnessTest` and `test_criteria_match_a_spec_path_inside_a_sentence`.
10. runlog open create/resume: pass. `CreateTest` and `ResumeTest`. state.run_logs sorts by name, which orders `.md` before `_NN.md` before the next second.
11. runlog no-clobber; driver run-log cases unedited: pass. `NoClobberTest`. `mark_dirty` maps `NamesTaken` to `DriverError` and keeps its own header (run-pass.py:352-370). `log_name` is re-exported.
12. Driver follows the full skip list: pass. `test_skip_list_reasons`, `test_no_harness_skips_a_high_risk_task`, `test_skip_check_error_logs_an_issue_and_launches` (run-pass.py:908-922).
13. manage.md calls, allow rules, load budget, no restated rule: pass. The calls are at Run log, Gate order, Risk and model choice, Owner answers, and Re-spec route, each alone and under `${CLAUDE_PLUGIN_ROOT}`. allow.sh:92-94 covers all three scripts. `test_allow_coverage` (19 OK) and `test_load_budget` (4 OK) pass in my lint run. `test_allow.py` passes per the implementer's record; I did not run it, since it is an acceptance test. A grep of commands/, agents/, pipelines/, references/, docs/, and templates/ finds no restatement of the old skip list, the model table, or the create-or-resume rule. The manage.md Rework in place text-only skip (line 907) is out of scope and was kept.
14. manage.md shrinks: pass. It goes from 169049 to 168019 bytes, which I measured myself and which matches the report.
15. No INVARIANTS.md regressions: pass (below).

## Invariants touched

- State upgrades are never skipped: holds. No template, REPO.md field, or state format changed. The `templates/REPO.md:72` comment points at "Risk and model choice", and that heading still exists (manage.md:959).
- Rules agree across agents: holds. One pre-existing loose statement is in the Non-blocking notes.
- Merging stays gated: holds. The new scripts and the run-pass edits make no `gh` call.
- Plugin paths stay portable: holds. Every new call uses `"${CLAUDE_PLUGIN_ROOT}/scripts/..."`.

## Mutation record check

`mutation-items.sh check <task checkout> origin/main ENG-255-implementer-5.md` exited 0 with no output: every item has a row and the hash is current. Reading the claim rows turned up the gap in the Blocking finding. The other failing lines are each the item's own assertion.

## Lint

`commands.lint` passes in the scratch: bash -n, py_compile, shellcheck, `test_allow_coverage`, `test_load_budget`, and migration-check.

## Bot reconciliation

No `reviewBot` block in REPO.md, so this section was skipped.

## UI inspection

Not run: `commands.preview` is empty and the diff has no browser UI.

## Non-blocking notes

- agents/review.md:130 says "acceptance-test does not run on a Chore". This was already loose at the base, where manage.md's never-skip paragraph applied. With gate-skip, a Chore whose diff edits a spec or whose criteria ask for one now runs acceptance-test in the driver too. The Chore check in review is still right; only the "stands in for it" reasoning is now partial. A follow-up could reword it. The file is outside this diff.
- gate-skip.py:77-79 `harness_config` stops scanning the `commands:` block at a column-0 comment line. A REPO.md with such a line before `  acceptance:` would read the command as empty. That only changes the result when `acceptanceHarness` is also empty (`skip no-harness`). The template has no such line.
- runlog.py:78-80: an OSError while writing the header, after `create` has made the file, exits 2 with an empty file left behind, against the header's "nothing written". This needs a disk error to happen.
- The driver and manager diff against the task checkout's `origin/<baseBranch>`. A stale ref only adds paths (the dependency's commits), which can only turn a skip into a run. It can never turn a run into a skip, apart from the risk and Type rules, which ignore paths.

## Coverage

- Read in full: scripts/model.py, scripts/gate-skip.py, scripts/runlog.py, the run-pass.py diff and its call sites (stage3, acceptance_launch, on_review, mark_dirty, respec, fast_path and stage4), the commands/manage.md and docs/guide.md diffs, tests/acceptance/test_model.py, test_gate_skip.py, test_runlog.py, and the test_run_pass.py diff.
- Also checked: state.py (`graph`, `run_logs`), graph.sh `list`, allow.sh rules, design/M6.md Contracts, and the readers of the run-log name (checks-evidence.sh, merge.sh, stale-body.sh, manage.md, all by name order).
- REPO.md Review checklist: I applied Every diff, Engine prompts, and Scripts. Bot and Hook do not apply.
- Not run: acceptance tests, as the review role does not run them.

## Required fixes

- [ ] tests/acceptance/test_gate_skip.py:93 - In the `spec-added` row of `test_each_reason_in_order`, set the task to `{"risk": "low", "criteria": ["- [ ] An acceptance test covers the widget."] + PLAIN}` so that rules 2 and 3 both hold. Moving the rule 3 check (`scripts/gate-skip.py:168-169`) above rule 2 (`:166-167`) must then fail the row: before, `acceptance: run spec-added`; after, `acceptance: run criteria`. Record that break as a claim row for `test_gate_skip.py:89` "in order".

## Verdict
verdict: REQUEST_CHANGES
tip: 3559cee63f10571df95bd6cf2789f99b73a3f043
text-only: no
