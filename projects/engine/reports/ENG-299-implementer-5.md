# ENG-299 implementer report

- Ticket ENG-299, branch `eng-299-port-batch-risk`, tip `7b8d310a5b221544ef4fc6dd13254709f4faa8b2`, checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-299-port-batch-risk`. Three commits on `origin/main` (c4a1099): the port, then two test commits that drop an assertion no break can fail.
- First pass (checkout created fresh, so no own-commit check applied). Prerequisites present: python3, shellcheck, git.

## Files touched

- `scripts/batch-risk.py` (new): port, stdlib, hand-parsed argv, docstring is the old header with `.py`.
- `scripts/batch-risk.sh`: deleted.
- `tests/acceptance/models/batch-risk.json` (new): one-shot, one state `clean`, 12 inputs/transitions, `origin.commit` c4a1099 (the base tip).
- `tests/acceptance/test_batch_risk_model.py` (new): `ModelCase` subclass plus `ModelOriginTest` (`.sh` gone, `.py` exists).
- `tests/acceptance/test_batch_risk.py`: `SCRIPT` and usage assertion to `.py`; new test for shebang, docstring and run without the exec bit.
- `tests/acceptance/test_gate.py`: `gate`/`start` take a script path; `stubbed_gate`; two new `StartTest` cases.
- `tests/acceptance/test_run_pass.py`: `test_batch_risk_fails` uses a `.py` stub and `.py` text; new `test_batch_risk_prints_no_tech_lead_model`.
- `scripts/gate.py`, `scripts/run-pass.py`, `scripts/model.py`: docstring and message names changed to `batch-risk.py` (both callers already used `script_cmd`).
- `scripts/simplify-proof.sh`: header comment only.
- `agents/simplify.md`, `commands/manage.md`, `references/manage/prs.md`, `commands/upgrade.md`: name `batch-risk.sh` to `batch-risk.py`.

## Tests run

- Model on the live `.sh` before the `.py` existed: 12 transitions passed (only the origin test failed, as expected).
- After the port: `test_batch_risk_model` (12 sh + 12 py transitions + origin), `test_batch_risk` (4), `test_gate` (21), `test_modelcheck`, `test_run_pass` (whole file earlier: 211 tests across six modules, all OK after fixing one assertion of mine), `test_plugin_callers`; final re-run of `test_gate test_batch_risk test_batch_risk_model test_modelcheck` (85) and `test_run_pass -k batch_risk` (2): OK.
- `bot/tests`: 163 tests OK (66 skipped, no discord.py).
- Invariants encoded: each rank's whole output and member order; unknown word counts high with exactly one warning, exit 0; leading-dash branch is a member; usage exit 2 with empty stdout; no file left behind (`is_clean`, checked after every transition); gate and fast path names.
- No acceptance spec file is written that needs `commands.acceptanceSetup` (unset); the acceptance suite was not run in full.

### Criteria coverage by caller

- Gate (`gate.py start`): `test_gate.StartTest.test_low_batch_skips_simplify_and_launches_the_suite_on_the_top` and `test_high_batch_launches_simplify_...` reach the batch risk with the `.sh` deleted (both pass).
- Fast path (`run-pass.py`): `test_run_pass` fast-path success cases that reach batch-risk (whole file passes with the `.sh` deleted); `test_plugin_callers` also stubs `batch-risk` through the resolver.
- Reader grep for the `issue:` and reason strings in `scripts/`, `bot/`, `tests/` found none beyond the tests edited.

## Pre-existing tests edited

- `test_batch_risk.py:SCRIPT` and `test_malformed_call_exits_2_with_usage_only` (usage text): file name `.sh` to `.py` (Scope item 3, Tests rule).
- `test_run_pass.py:test_batch_risk_fails`: stub became a `.py` failing stub; expected text names `.py` (Scope item 3).
- `test_gate.py:GateCase.gate/start`: optional `script` parameter, default unchanged.

## Doc claims

- `scripts/batch-risk.py` docstring is the old header with `.sh` to `.py`; every sentence is the old one and checked by the model (stdout order, exit 0/2, warning). "Reads no file and calls nothing" holds: only `sys.argv` and print (`is_clean` checks no file is written).
- `gate.py`, `run-pass.py`, `model.py`, `simplify-proof.sh`, prompts: name changes only.

## Pinned outputs

- `test_unknown_risk_word_warning_names_the_script`: with a member risk `hgih`, the gate log line is `issue: batch-risk.py: batch-risk.py: unknown risk 'hgih' for eng-1; counted as high`. The doubled prefix is the base behavior (gate prefixes the script's own warning, which already starts with the name); a port never changes it.

## Mutation checks

`at 7b8d310a5b221544ef4fc6dd13254709f4faa8b2 892a57ef1195ec4f`

All breaks ran in the `mutate-299` scratch (`checkout.sh scratch`, no dependencies to install; the repo's tests need only the stdlib). Its test files were synced from the task checkout and committed there, then the scratch was removed. `tree-record.sh` on the task checkout before and after: empty status listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times (checkout clean, committed).

Model breaks in `scripts/batch-risk.py`, `-k _py_` of `test_batch_risk_model`; the failing check is each named transition's own exit/stdout/stderr/state check.

| item | break | failed on |
|------|-------|-----------|
| model all-low | trim every member (`'trim'`) | `test_py_all_low` stdout line `member: a skip` |
| model low-and-standard | `batch = rank` (last wins) | `test_py_low_and_standard` stdout `risk: standard` |
| model high-bottom | same, and `'skip'` for every member | `test_py_high_bottom` |
| model high-middle | same | `test_py_high_middle` |
| model high-top | `'skip'` for every member | `test_py_high_top` |
| model unknown-typo | `if word not in RANKS and branch == argv[0]` (warn only for the first member); no warning (`pass`) | `test_py_unknown_typo` stderr line count/pattern |
| model unknown-case | rejected alternative: `word = word.lower()` before the check (case-insensitive) | `test_py_unknown_case` stderr empty vs one warning |
| model unknown-empty | `if word and word not in RANKS` | `test_py_unknown_empty` stderr |
| unknown word exit 0 | `sys.exit(1)` on unknown | `test_py_unknown_case/empty/typo` exit code |
| model no-arguments | usage condition `len(argv) % 2` only | `test_py_no_arguments` exit |
| model odd-count | usage condition `if not argv` only | `test_py_odd_count` exit |
| usage exit 2 / empty stdout / usage line | `return 1`; usage line to stdout | `test_py_no_arguments`, `test_py_odd_count` |
| model dash-h | rejected alternative: leading-dash arg is usage (option parsing) | `test_py_dash_h` exit |
| model dash-help | drop `--help` from argv | `test_py_dash_help` stdout |
| no file left | `open('stray','w')` | every transition, state `is_clean` false afterwards |
| member order | `members.insert(0, ...)` | `all_low`, `high_*`, `unknown_*` |
| tech-lead/simplify table | `BATCH[min(batch,1)]`; low model `opus` | `high_*`; `all_low` |

Item and claim rows (the stable-line forms):

| item | break | failing line |
|------|-------|--------------|
| tests/acceptance/test_batch_risk.py:73 | usage text `x.py` | tests/acceptance/test_batch_risk.py:73 |
| tests/acceptance/test_batch_risk.py:75 | `__main__` exits 1 (test def: every claim below) | tests/acceptance/test_batch_risk.py:84 |
| claim tests/acceptance/test_batch_risk.py:80 starts with `#!/usr/bin/env python3` | shebang `#!/usr/bin/python3` | tests/acceptance/test_batch_risk.py:80 |
| claim tests/acceptance/test_batch_risk.py:81 docstring names `batch-risk.py` | `Usage: x.py` | tests/acceptance/test_batch_risk.py:81 |
| claim tests/acceptance/test_batch_risk.py:82 docstring names no `.sh` | docstring mentions `batch-risk.sh` | tests/acceptance/test_batch_risk.py:82 |
| claim tests/acceptance/test_batch_risk.py:84 runs successfully without the exec bit | `__main__` exits 1 | tests/acceptance/test_batch_risk.py:84 |
| tests/acceptance/test_batch_risk.py:80 | shebang `#!/usr/bin/python3` | tests/acceptance/test_batch_risk.py:80 |
| tests/acceptance/test_batch_risk.py:81 | `Usage: x.py` | tests/acceptance/test_batch_risk.py:81 |
| tests/acceptance/test_batch_risk.py:82 | docstring mentions `batch-risk.sh` | tests/acceptance/test_batch_risk.py:82 |
| tests/acceptance/test_batch_risk.py:84 | `__main__` exits 1 | tests/acceptance/test_batch_risk.py:84 |
| tests/acceptance/test_batch_risk_model.py:68 | create `scripts/batch-risk.sh`; then move `batch-risk.py` away | tests/acceptance/test_batch_risk_model.py:69 |
| claim tests/acceptance/test_batch_risk_model.py:69 the `.sh` is gone | create `scripts/batch-risk.sh` | tests/acceptance/test_batch_risk_model.py:69 |
| claim tests/acceptance/test_batch_risk_model.py:70 the `.py` exists | move `scripts/batch-risk.py` away | tests/acceptance/test_batch_risk_model.py:70 |
| tests/acceptance/test_batch_risk_model.py:69 | create `scripts/batch-risk.sh` | tests/acceptance/test_batch_risk_model.py:69 |
| tests/acceptance/test_batch_risk_model.py:70 | move `scripts/batch-risk.py` away | tests/acceptance/test_batch_risk_model.py:70 |
| tests/acceptance/test_gate.py:132 | failure branch risk `standard` | tests/acceptance/test_gate.py:136 |
| claim tests/acceptance/test_gate.py:135 issue names script and exit code | issue says `batch-risk.sh exit` (base text) | tests/acceptance/test_gate.py:135 |
| claim tests/acceptance/test_gate.py:136 batch risk high, simplify run | failure branch risk `standard` | tests/acceptance/test_gate.py:136 |
| claim tests/acceptance/test_gate.py:137 every member launched as trim | failure branch trims `skip` | tests/acceptance/test_gate.py:137 |
| tests/acceptance/test_gate.py:135 | issue says `batch-risk.sh exit` (base text) | tests/acceptance/test_gate.py:135 |
| tests/acceptance/test_gate.py:136 | failure branch risk `standard` | tests/acceptance/test_gate.py:136 |
| tests/acceptance/test_gate.py:137 | failure branch trims `skip` | tests/acceptance/test_gate.py:137 |
| tests/acceptance/test_gate.py:140 | warning issue says `batch-risk.sh:` | tests/acceptance/test_gate.py:143 |
| claim tests/acceptance/test_gate.py:143 warning issue names `batch-risk.py` | warning issue says `batch-risk.sh:` | tests/acceptance/test_gate.py:143 |
| tests/acceptance/test_gate.py:143 | warning issue says `batch-risk.sh:` | tests/acceptance/test_gate.py:143 |
| tests/acceptance/test_gate.py:144 | success branch forces simplify `none` | tests/acceptance/test_gate.py:144 |
| tests/acceptance/test_run_pass.py:1420 | reason says `batch-risk.sh exit` | tests/acceptance/test_run_pass.py:1420 |
| tests/acceptance/test_run_pass.py:1422 | reason says `batch-risk.sh printed`; tech-lead check removed | tests/acceptance/test_run_pass.py:1426 |
| claim tests/acceptance/test_run_pass.py:1426 no-model reason names `batch-risk.py` | reason says `batch-risk.sh printed` | tests/acceptance/test_run_pass.py:1426 |
| tests/acceptance/test_run_pass.py:1426 | reason says `batch-risk.sh printed`; tech-lead check removed | tests/acceptance/test_run_pass.py:1426 |

Two assertions no break could fail were deleted: `launch simplify` startswith in the failing-gate case, and `calls() == []` in the no-model case. Claims of `test_failing_batch_risk_treats_every_member_as_high`: names script and code (135), risk high and simplify run (136), every member trim (137). On Bug-style "base behavior": breaks 135, 143, 1420, 1426 reproduce the base `.sh` text.

## Codegen, build, lint

- No codegen or build command set. `commands.lint`: py_compile, `bash -n`, shellcheck, `test_allow_coverage`, `test_load_budget`, `migration-check`: all pass. `commands.unit`: OK.

## Invariant check

- Rules agree across agents: every statement in `commands/`, `references/`, `agents/` names `batch-risk.py` (grep finds `batch-risk.sh` only in the model's origin path and the origin test).
- Plugin paths portable: no call line changed. State upgrades: no migration edited. Bot: untouched. Merging gated: script reads no file, calls nothing.

## Unverified assumptions added

None.

## Defects fixed / out-of-scope findings

- None. Observation (not changed): the gate's warning `issue:` doubles the script name prefix; base behavior.

## Verdict
verdict: needs_review
tip: 7b8d310a5b221544ef4fc6dd13254709f4faa8b2
