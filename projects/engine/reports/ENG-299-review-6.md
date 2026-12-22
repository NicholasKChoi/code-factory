# ENG-299 review 6

Branch `eng-299-port-batch-risk`, tip `7b8d310a5b221544ef4fc6dd13254709f4faa8b2`, base `origin/main`
(`c4a1099df1b306d8d2d0c2dd2762187f0e46f759`). Full review (first review of this ticket). Scratch
`review-eng-299-port-batch-risk`.

## Blocking findings

- tests/acceptance/test_batch_risk.py:75 (assertion at :83-84) - test - `test_script_is_a_python3_file_run_without_the_exec_bit` claims the script runs "without the exec bit", but no assertion checks that the file has no exec bit. The run at :83 goes through `Scratch.run`, which invokes `sys.executable <path>` whatever the mode, so the test passes the same way on a `100755` file. Its meaning (criterion 7: "a test runs `python3 scripts/batch-risk.py` successfully without the exec bit") depends on the file's mode, and common.md Tests requires asserting a data precondition first. The implementer's claim row for this claim (`claim tests/acceptance/test_batch_risk.py:84 runs successfully without the exec bit`) is failed only by a `__main__ exits 1` break, which checks "runs successfully", not "without the exec bit". - why it matters: if the file gains the exec bit (`git update-index --chmod=+x`, or a `chmod +x` during a later edit), the test still passes while claiming the opposite, so criterion 7 stops being checked without anyone noticing. - direction: before the run at :83, add `self.assertFalse(os.stat(path).st_mode & 0o111, "scripts/batch-risk.py has an exec bit")`. The production change it fails on is `scripts/batch-risk.py`'s mode: its index mode is `100644` today (`git ls-files -s`), so `st_mode & 0o111` is `0`; after `chmod 0755` or `git update-index --chmod=+x scripts/batch-risk.py` it is `0o111`. Record the break and its failing line as the claim row for "without the exec bit".

## Acceptance criteria

1. Model passes for `sh` before the `.py` and for both after; covers Scope item 1; loads without `ModelError`; `origin.commit` is the base tip - **pass**. `origin.commit` `c4a1099...` equals `origin/main`. The model has 12 inputs and transitions covering every listed case, plus the `clean` state predicate (`git status --porcelain --ignored` empty and only `.git`, `README.md`), which `_assert_state_after` checks after every transition. The implementer's record has the sh run before the port (12 passed) and both impls after.
2. Each batch rank's whole output fixed; fails under trim-all, trim-none, or reorder - **pass**. `stream_problem` (modelcheck.py:241) requires exact line count and order. The all-low, low-and-standard, and high-bottom/middle/top transitions pin every line, and the record's breaks (`'trim'` always, `'skip'` always, `members.insert(0, ...)`) each fail.
3. Unknown word counted high, exactly one stderr line, exit 0; fails on non-zero exit, no warning, or one per member - **pass**. unknown-typo has one unknown among three members (a per-member warning gives 3 lines, so it fails), plus unknown-case (`High`, with the rejected `.lower()` alternative recorded) and unknown-empty.
4. `-h`/`--help` taken as members, exit 0 - **pass** (dash-h, dash-help; the option-parsing break is recorded).
5. No args / odd count: exit 2, empty stdout, usage naming `batch-risk.py` - **pass** (model `^usage: {script} ` with `{script}` = `batch-risk.py` for py; `test_batch_risk.py:73`).
6. ENG-264 missing-model check passes with the `.sh` gone; a test asserts `.sh` absent and `.py` present - **pass**. `modelcheck.py:25` lists `batch-risk`, and `models/batch-risk.json` exists. `test_batch_risk_model.py:68-70` makes both assertions.
7. Shebang, docstring names `.py` and no `.sh`, runs via `python3` without the exec bit - **fail**. The shebang and docstring assertions (:80-82) hold, but the exec-bit precondition is never asserted (blocking finding above). The production file itself complies (mode 100644, correct shebang and docstring).
8. Batch gate and fast path get the batch risk with the `.sh` deleted - **pass** (by record). `test_gate.StartTest` low/high batch cases and the `test_run_pass` fast-path cases are listed in the report. Both callers use the resolver (`gate.py:296` `run_script("batch-risk", ...)`, `run-pass.py:933` `self.script("batch-risk", ...)`).
9. Gate `issue:` names `batch-risk.py` and the exit code, every member treated high; unknown-word warning names `.py`; fast-path reasons name `.py`; no reader breaks - **pass**. `test_gate.py:132-138` (stubbed failing `.py`, two low members, so high/run/trim can only come from the failure branch) and `:140-144`. `test_run_pass.py:1415-1420` and `:1422-1427`. My grep of the whole tree outside `migrations/` found no reader of `batch-risk.sh` text.
10. No statement in commands/references/agents/pipelines/docs/templates/README names `batch-risk.sh`; upgrade.md list names `.py` - **pass** (grep: the only `batch-risk.sh` left is the model's `origin.path` and the origin test; `commands/upgrade.md:63` names `batch-risk.py`).
11. Other pre-existing tests keep their assertions; lint, load budget, and allow coverage pass; `bash -n`/shellcheck pass on `simplify-proof.sh` - **pass**. The pre-existing edits are `SCRIPT`, the usage text (`test_batch_risk.py:73`), the `test_batch_risk_fails` stub and its message (`test_run_pass.py:1416,1420`), and the `GateCase.gate/start` optional `script` param (default unchanged, no assertion touched). All are covered by Scope item 3's rule. `commands.lint` passed in the scratch, shellcheck included (present at /usr/bin/shellcheck).
12. No INVARIANTS.md regressions - **pass** (below).

## Invariants touched

- Rules agree across agents: **holds**. All four prompt statements were renamed consistently, and no other statement names the `.sh`.
- Plugin paths stay portable: **holds**. No call line changed.
- State upgrades are never skipped: **holds**. No migration, template, or state script was touched.
- No owner answer is lost: **holds**. No bot change.
- Merging stays gated: **holds**. `batch-risk.py` reads only argv and prints, and no gh calls were added.

## Port equivalence (read against the deleted `.sh`)

- The usage condition (`not argv or len(argv) % 2`) matches `$# == 0 || $# % 2 != 0`.
- The unknown-word warning text and its per-occurrence emission match.
- The batch is the max rank, and members are trimmed only at the high rank, in input order.
- The output block order matches.
- Exit 2 prints to stderr only. Exit 0 otherwise.
- Hand-parsed argv, no argparse.
- The docstring is the old header verbatim, with `.sh` changed to `.py`.

I found no inversion.

## Mutation record check

`mutation-items.sh check` over `origin/main` with `ENG-299-implementer-5.md`: exit 0. It printed nothing except `skipped tests/acceptance/models/batch-risk.json: unrecognized test file kind`. The model JSON's transitions are covered by the report's per-transition rows (`model <id>`), which I checked by reading. Each names a working wrong implementation, rejected alternatives included. By reading, the item and claim rows' failing lines are the items' own assertions, except the exec-bit claim above. `test_run_pass.py:1419` `calls() == []` is a pre-existing, untouched assertion, outside the unit.

## Lint

`commands.lint` (bash -n, py_compile, shellcheck -S warning, test_allow_coverage 20 OK, test_load_budget 8 OK, migration-check exit 0): clean.

## Bot reconciliation

There is no `reviewBot` block in REPO.md, so this section was skipped.

## Conventions

- `stubbed_gate` (test_gate.py:125) copies `scripts/` into a scratch plugin and overwrites one script. This matches the per-file helpers at `test_rework.py:108-111` and `test_automerge.py:258`. The repo has no shared helper for it.
- The new model test follows `test_allow_model.py` / `test_checkout_model.py` (module docstring, `ModelCase` subclass, `state_`/`is_`/`input_` methods).
- `batch-risk.py` follows the ported-script shape: shebang, docstring header, `main(argv)`, `sys.exit(main(sys.argv[1:]))`.

## Non-blocking notes

- `$FACTORY_DIR/CONTEXT.md` Key surfaces still says "`scripts/batch-risk.sh` output (...)". It is a state file outside this diff. The manager should change it to `scripts/batch-risk.py` on merge.
- The gate's warning `issue:` doubles the name (`issue: batch-risk.py: batch-risk.py: unknown risk ...`). This is base behavior, kept by the port per the design's "a port never fixes behavior". If wanted, it is a BACKLOG follow-up.

## Coverage

- Reviewed every file in `git diff origin/main...HEAD`. That is the 4 prompts, `scripts/batch-risk.py`, the deleted `.sh`, `gate.py`, `run-pass.py`, `model.py`, `simplify-proof.sh`, the model JSON, and the 4 test files.
- Also read: `modelcheck.py` (run and stream matching), `fixture.py` `Scratch.run`, `test_allow_model.py`, and sibling plugin-copy helpers.
- I ran no acceptance tests (the role forbids it). Criteria 1 and 8 rest on the implementer's run record.
- No UI, no `commands.preview`, so there was no UI inspection.
- REPO.md Review checklist, Every diff and Scripts sections: no REPO.md field or format changed. No git or destructive steps were added. Staging is not touched. The script relies on no environment.
- No `REVIEW.md` exists at the repo root. No LSP tool was available.

## Required fixes

- [ ] tests/acceptance/test_batch_risk.py:83 - Before the run, add `self.assertFalse(os.stat(path).st_mode & 0o111, "scripts/batch-risk.py has an exec bit")`, so the "without the exec bit" claim is asserted. It fails when `scripts/batch-risk.py` gets the exec bit (`chmod 0755` / `git update-index --chmod=+x`: `st_mode & 0o111` goes from `0` to `0o111`). Record that break, with the new line as its failing line, in the claim row for "without the exec bit".

## Verdict
verdict: REQUEST_CHANGES
tip: 7b8d310a5b221544ef4fc6dd13254709f4faa8b2
text-only: no
