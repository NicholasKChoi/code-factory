# ENG-300 review 4

- Ticket: ENG-300 (Port simplify-proof.sh to simplify-proof.py)
- Branch: eng-300-port-simplify-proof, tip bb87e5f0a7e9722cae973af254e6e9d52bbb6f27
- Base: origin/main f04bd5d8268c5ed5bad76cb76831b33077750831 (the merge-base, and the model's `origin.commit`)
- Mode: first review (full branch). Scratch: `review-eng-300-port-simplify-proof`.

## Blocking findings

- tests/acceptance/models/simplify-proof.json:39,51,54-58 - test - the implementer's record does not give a failing break for seven model transitions (table rows of the added model test): `gap-top-relaunch`, `stray-relaunch`, `no-arguments`, `no-report`, `empty-report`, `no-members`, `partial-member`. The model part of the record is a per-break table whose "failing tests" lists are partial. The `stop return 4 -> 3` break names only the `bad-commit`, `empty-value`, and `gap-middle` relaunch tests. The `usage and fail exit 1` break names only `test_py_bad_run` and `test_py_bad_mark`. No other break names any of these seven. `mutation-items.sh` skips the JSON (`unrecognized test file kind`), so the per-row record is the only evidence that each row can fail. The `test_simplify_proof.py` empty-report row in this same ticket shows the risk: it looked live and passed under its break (fixed in 10c6dc8). The ENG-299 port recorded one `model <id>` row per transition. - why it matters: the rule is that every row of a test the implementer adds has a recorded failing break. A row with no recorded break counts as missing from the record. - direction: in a new implementer report, add one row per model transition, first cell `model <transition id>`, giving the break and the generated test that failed (`test_py_<id>`). At minimum cover the seven above. Re-run `return 4` -> `return 3` in `main` (`scripts/simplify-proof.py:108`) for `gap-top-relaunch` and `stray-relaunch`. Re-run `usage()` `sys.exit(2)` -> `sys.exit(1)` (`scripts/simplify-proof.py:45`) for the five usage rows. Record each row's failing test from the actual run, not by inference. No code change is expected.

## Acceptance criteria

1. Model loads, every documented exit used, passes on both impls, mutations of exit/verdict/rerun fail a model test - **pass** for the code, record gap above. Exits `[0, 2, 3, 4]` are each used (pass rows, usage/error rows, relaunch rows, stop rows). The record shows the `sh` impl (archive at f04bd5d) and the `py` impl each pass 31 transitions. That archive is the base tip, so it is the live `.sh` byte for byte. Breaks are recorded for exit change (`return 3`->`0`, `4`->`3`, `0`->`3`, exit 1), the dropped `verdict relaunch` line, and `rerun` for a rebase-only member (`test_py_bad_commit_first`). `stream_problem` (modelcheck.py:241) matches the exact line count and order, so an extra or reordered line fails.
2. Existing `test_simplify_proof.py` cases pass against the `.py` with assertions kept apart from path and name - **pass** (by record: 16 pass). The diff touches only `SCRIPT`, `header_exits`, the added assertions in `test_bad_arguments_are_error`, and the allow test, each under Scope item 3.
3. A non-ancestor `commit` proof does not count, while the same SHA on the branch does - **pass**. Covered by `test_sha_on_another_branch_counts_as_missing` and `test_sha_proof_cases` ("the branch tip", "below the branch tip"), plus model `bad-commit` (SHA of `other`) and `all-proved` (SHA of `a`). The record includes the presence-only alternative failing `test_py_bad_commit_*`.
4. Usage and error messages name `.py`, never `.sh`, and a test reads stderr - **pass** (`test_simplify_proof.py:152-153`, `:165`; model stderr patterns `^usage: {script} ` / `^{script}: ` with `{script}` = `simplify-proof.py`).
5. Allow test: the `python3 .../simplify-proof.py *` rule is emitted and written, and no `.sh` rule is - **pass** (`test_simplify_proof.py:184-190`; the `.sh`-present break fails :190).
6. `test_gate.py` simplify-proof cases pass with no `.sh` - **pass** (by record: 21 pass). `gate.py:357` calls `run_script("simplify-proof", ...)` through `plugin.script_cmd`, and the `.sh` is deleted on the branch.
7. `test_allow_coverage.py` and `test_load_budget.py` pass, and the prompts name `.py` - **pass**. I ran `commands.lint`, which includes both: 20 and 8 OK. `agents/simplify.md:57` and `commands/upgrade.md:60` name `simplify-proof.py`, and a grep outside `migrations/` finds no other `simplify-proof.sh` except the model's `origin.path` and the tests that assert it is absent.
8. Docstring equals the archived header with the name changed, by a test - **pass** (`HeaderTest`, `test_simplify_proof.py:169-176`). I diffed the two by hand: identical apart from the name. `ast.get_docstring`'s cleandoc is a no-op here, because the lines after the first have no common indent.
9. `py_compile` passes, and the full acceptance suite and the model test pass - **unverified** for the full suite. `py_compile` passed in my lint run. The implementer's `test-parallel.py` run timed out at 580 s and is not confirmed. Review runs no acceptance suite, so the acceptance-test stage or CI must confirm it.
10. Report lists every edited test and every reader found - **pass** (Pre-existing tests edited, Search for readers).
11. No INVARIANTS.md regressions - **pass** (below).

## Invariants touched

- Merging stays gated (scripts/**): holds. The script only reads a report and runs `git merge-base --is-ancestor`, with no gh call.
- Rules agree across agents (agents/**, commands/**): holds. The proof-line grammar is unchanged, and every prompt that names the script now names `.py`. No other prompt states the proof-line forms; `agents/simplify.md` points at the header.
- Plugin paths stay portable: holds (`${CLAUDE_PLUGIN_ROOT}/scripts/simplify-proof.py`).
- State upgrades are never skipped: not touched (no template, state format, or migration change). No owner answer is lost: not touched (no bot change).

## Behavior equivalence (.sh at base vs .py)

I traced each path. The run-word and empty-report check comes before the member-count check (`$# == 0 || $# % 3`), which comes before member parsing, the checkout dir check, and the report read: the same order with the same exits (2). The `PROOF` regex, the alphanumeric filter, `verified`, the range loop, and the exits 0/3/4 are unchanged. An uncaught exception (a git timeout) exits 1 in both. No behavior change found.

## Bot reconciliation

No `reviewBot` block in REPO.md, so this section was skipped.

## Non-blocking notes

- Scope item 1 asks for the model to pass "on the live `.sh` before the `.py` exists". The record shows the `sh` impl run from the archive at the base tip, not a run before the port commit. The two are the same file, so this is equivalent, but the order is not recorded.
- `test_simplify_proof.py:10` `ORIGIN` repeats the model's `origin.commit` as a second constant. This follows the sibling pattern in `test_agent_foreground_guard.py:70` and `test_tree_record.py:63`.
- `test_simplify_proof_model.py:141` claim "the py exists" has its failing line 143 by elimination, since the printed output was cut off. That reading is sound: line 142 holds when only the `.py` is renamed away.

## Coverage

- Reviewed every file in `git diff origin/main...HEAD`: `scripts/simplify-proof.py` (against the deleted `scripts/simplify-proof.sh` at the base), `scripts/gate.py`, `agents/simplify.md`, `commands/upgrade.md`, `tests/acceptance/models/simplify-proof.json`, `tests/acceptance/test_simplify_proof_model.py`, `tests/acceptance/test_simplify_proof.py`.
- Siblings compared:
  - `scripts/batch-risk.py`: `main(argv)`, `sys.exit(main(sys.argv[1:]))`, mode 100644.
  - `tests/acceptance/test_batch_risk_model.py`: `ModelCase`, `with_state = False`, the `ModelOriginTest` shape.
  - `tests/acceptance/test_agent_foreground_guard.py:70`: archived-header comparison via `Scratch.old_scripts`.
  - Also read: `modelcheck.py` (`_run_transition`, `stream_problem`, the `missing_models` names list at :30), `fixture.py` `old_scripts`, `gate.py` `run_script`.
- `mutation-items.sh check` over origin/main with `ENG-300-implementer-3.md`: exit 0. It printed only `skipped tests/acceptance/models/simplify-proof.json: unrecognized test file kind`, and the hash `b1f9fa4895c3721a` at bb87e5f is current. I checked by reading that each item and claim row's failing line is that item's own assertion.
- Lint: `commands.lint` ran clean in the scratch (`bash -n`, `py_compile`, shellcheck step, allow-coverage, load-budget, migration-check).
- REPO.md Review checklist: Every diff (no REPO.md field or format change; plugin paths; rule consistency grep) and Scripts (usage header vs parsing and exits; `git -C <checkout>` runs in the member's checkout, which is checked to be a dir first; no systemd or PATH reliance beyond the existing `git`; no staging or destructive step). Engine prompts: the two one-word prompt edits add no step.
- UI inspection: not run, because `commands.preview` is empty and the diff has no UI.
- I did not run the full acceptance suite or the test files (review runs none). Criterion 9 stays unverified.

## Required fixes

- [ ] tests/acceptance/models/simplify-proof.json:39 - In a new implementer report, add a Mutation checks row per model transition, first cell `model <transition id>`, giving the break and the failing generated test from an actual run. Cover at least `gap-top-relaunch` and `stray-relaunch` (break: `scripts/simplify-proof.py:108` `return 4` -> `return 3`), and `no-arguments`, `no-report`, `empty-report`, `no-members`, `partial-member` (break: `scripts/simplify-proof.py:45` `sys.exit(2)` -> `sys.exit(1)`). No code change expected.

## Verdict

verdict: REQUEST_CHANGES
tip: bb87e5f0a7e9722cae973af254e6e9d52bbb6f27
text-only: no
