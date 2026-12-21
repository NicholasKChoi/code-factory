# ENG-255 review 8

- Branch `eng-255-model-gate-skip-runlog-scripts`, tip 44a61a5414d1c122d04001224fca59540ab455c8, base `origin/main` (3ddccee). Risk high.
- Delta review after Rework 1, against 3559cee63f10571df95bd6cf2789f99b73a3f043, the tip review 6 bounced (`text-only: no`).
- Scratch: `worktrees/review-eng-255-model-gate-skip-runlog-scripts`.

## Blocking findings

None.

## Delta

`git diff 3559cee..HEAD` is one commit (44a61a5). It changes 3 lines in one file, `tests/acceptance/test_gate_skip.py`. The `spec-added` row of `test_each_reason_in_order` (lines 93-94) now uses the task `{"risk": "low", "criteria": ["- [ ] An acceptance test covers the widget."] + PLAIN}`. That is the review 6 Required fix word for word. The diff touches nothing else.

- Precondition: the row's diff has `tests/acceptance/test_widget.py`, which matches the spec pattern, so rule 2 holds. Its criterion contains "acceptance test", which `PHRASE` matches, so rule 3 also holds. `scripts/gate-skip.py:166-169` checks rule 2 first and returns `run spec-added`, which is what the row expects. If rule 3 moved above rule 2, the row would get `run criteria` and fail.
- The mutation record (implementer-7) has break GR, `gate-skip.py:166-169` with criteria moved first. It is a claim row for `test_gate_skip.py:89` "in order" and is also listed in the `:106` row set. It fails at `:110`, the row's own `assert_decides` call.
- Test files across the whole branch: `git diff 3559cee..HEAD` changes no test file except this one. The other test files (test_model.py, test_runlog.py, test_run_pass.py) are byte-identical to what review 6 checked against the Bar, so no test was deleted or weakened.

## Acceptance criteria

No criterion is tagged `(rework 1)` or `(respec 1)` by this rework. The `(respec 1)` criteria come from before review 6, which passed them, and the delta does not touch the code they cover.

1. model.py table, fallback, unknown risk: pass (review 6; untouched).
2. model.py flags: pass (review 6; untouched).
3. REPO.md `models` override: pass (review 6; untouched).
4. Driver model choice unchanged: pass (review 6; untouched).
5. gate-skip reasons in order: **pass**. Review 6 failed it because swapping rules 2 and 3 went uncaught. The `spec-added` row now catches that swap (break GR, see Delta).
6. Never-skip for a spec: pass (review 6; untouched).
7. Fails toward run, exit 2 inputs: pass (review 6; untouched).
8. branchTip, not HEAD: pass (review 6; untouched).
9. Harness without a path token, substring rule 3: pass (review 6; untouched).
10. runlog open create/resume: pass (review 6; untouched).
11. runlog no-clobber; driver run-log cases unedited: pass (review 6; untouched).
12. Driver follows the full skip list: pass (review 6; untouched).
13. manage.md calls, allow rules, load budget: pass. `test_allow_coverage` (19 OK) and `test_load_budget` (4 OK) are green in this lint run.
14. manage.md shrinks: pass (unchanged at 168019 bytes, down from 169049).
15. No INVARIANTS.md regressions: pass.

## Invariants touched

The delta changes one test row and no production code, prompt, template, or state format. Every invariant review 6 found holding still holds: state upgrades are never skipped, rules agree across agents, merging stays gated, and plugin paths stay portable.

## Mutation record check

I ran `mutation-items.sh check <task checkout> origin/main ENG-255-implementer-5.md ENG-255-implementer-7.md` over the full range. It exited 0 with no output: every item has an item row and the newest hash is current. No acceptance-test report exists for this ticket, so I used no `--skip-hash` or `--skip-item`. Reading the claim rows: the "in order" claim now lists G11, G15, and GR, and together these pin every adjacent pair of rules. Each failing line is the item's own `assert_decides` assertion.

## Lint

I ran `commands.lint` in the scratch and it passed (exit 0): bash -n, py_compile, shellcheck -S warning, test_allow_coverage, test_load_budget, and migration-check.

## Bot reconciliation

REPO.md has no `reviewBot` block, so I skipped this section.

## UI inspection

I did not run it: `commands.preview` is empty and the diff has no browser UI.

## Non-blocking notes

Review 6's notes still apply and are unchanged by this delta: the agents/review.md:130 Chore wording, the column-0 comment handling in `harness_config`, and the runlog header OSError case.

## Coverage

- I reviewed the delta (`tests/acceptance/test_gate_skip.py`), plus `scripts/gate-skip.py:155-182`, which the changed row exercises.
- I checked `git diff --stat` for the test files across the branch and for the delta.
- REPO.md Review checklist: Every diff and Scripts apply to a test-only delta, and nothing came up.
- Not run: acceptance tests, since the review role does not run them.

## Verdict
verdict: APPROVE
tip: 44a61a5414d1c122d04001224fca59540ab455c8
