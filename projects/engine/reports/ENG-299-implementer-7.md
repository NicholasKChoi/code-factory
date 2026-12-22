# ENG-299 implementer report (rework 1)

- Ticket ENG-299, branch `eng-299-port-batch-risk`, tip `1dd6bcddb48fb2b504f5467d430703f92dab3c8e`, checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-299-port-batch-risk`. One commit on top of the bounced tip 7b8d310. Reused checkout (`checkout.sh task` not re-called; no sync, so the own-commit check does not apply).

## Files touched

- `tests/acceptance/test_batch_risk.py`: added `self.assertFalse(os.stat(path).st_mode & 0o111, "scripts/batch-risk.py has an exec bit")` before the run in `test_script_is_a_python3_file_run_without_the_exec_bit` (line 83). This was the one Required-fixes item; it is ticked.

## Tests run

- `python3 -m unittest discover -s tests/acceptance -p 'test_batch_risk.py'`: 4 tests OK.
- Invariant encoded: `scripts/batch-risk.py` carries no exec bit, so the run that follows proves it works under `python3` alone.
- No other file changed, so the earlier full-suite, lint, and unit results (implementer-5) stand; I did not rerun them.
- No acceptance spec file added or edited.

## Pre-existing tests edited

None this pass.

## Doc claims

None added or changed.

## Mutation checks

`at 1dd6bcddb48fb2b504f5467d430703f92dab3c8e 03b2da515d1c22ea`

The one new break ran in the `mutate-299` scratch (`checkout.sh scratch`; nothing to install, tests are stdlib only; no codegen set). In it, `chmod 755 scripts/batch-risk.py` made `test_script_is_a_python3_file_run_without_the_exec_bit` fail at `test_batch_risk.py:83` (`AssertionError: 73 is not false : scripts/batch-risk.py has an exec bit`). I reset it with `git checkout -- scripts/batch-risk.py`, and `git diff --exit-code` was clean. `tree-record.sh` on the task checkout before and after: `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times (clean, committed). The scratch was removed.

The only changed lines in this pass are in `test_batch_risk.py`. Insertion at line 83 moved the old line 84 to 85. Rows for the other files are unchanged from implementer-5 (their text and lines did not change) and are restated here with the break, the alternative, and the failing line.

Model breaks in `scripts/batch-risk.py`, `-k _py_` of `test_batch_risk_model` (unchanged from implementer-5; each fails on the named transition's own exit/stdout/stderr/state check): all-low trims every member (`test_py_all_low`); `batch = rank` last-wins (`test_py_low_and_standard`); high bottom/middle/top all-`skip` or reversed order (`test_py_high_*`); unknown-typo warns only for the first member or not at all (`test_py_unknown_typo`); unknown-case `word.lower()` rejected alternative (`test_py_unknown_case`); unknown-empty `if word and ...` (`test_py_unknown_empty`); unknown exit 1; no-arguments and odd-count usage conditions (`test_py_no_arguments`, `test_py_odd_count`); option parsing for `-h` (`test_py_dash_h`) and dropped `--help` (`test_py_dash_help`); a stray file written (`is_clean` false); `members.insert(0, ...)`; wrong tech-lead/simplify table.

| item | break | failing line |
|------|-------|--------------|
| tests/acceptance/test_batch_risk.py:73 | usage text `x.py` | tests/acceptance/test_batch_risk.py:73 |
| tests/acceptance/test_batch_risk.py:75 | `__main__` exits 1 (test def: every claim below) | tests/acceptance/test_batch_risk.py:85 |
| claim tests/acceptance/test_batch_risk.py:80 starts with `#!/usr/bin/env python3` | shebang `#!/usr/bin/python3` | tests/acceptance/test_batch_risk.py:80 |
| claim tests/acceptance/test_batch_risk.py:81 docstring names `batch-risk.py` | `Usage: x.py` | tests/acceptance/test_batch_risk.py:81 |
| claim tests/acceptance/test_batch_risk.py:82 docstring names no `.sh` | docstring mentions `batch-risk.sh` | tests/acceptance/test_batch_risk.py:82 |
| claim tests/acceptance/test_batch_risk.py:83 without the exec bit | `chmod 0755 scripts/batch-risk.py` (`st_mode & 0o111` goes 0 to 0o111) | tests/acceptance/test_batch_risk.py:83 |
| claim tests/acceptance/test_batch_risk.py:85 runs successfully | `__main__` exits 1 | tests/acceptance/test_batch_risk.py:85 |
| tests/acceptance/test_batch_risk.py:80 | shebang `#!/usr/bin/python3` | tests/acceptance/test_batch_risk.py:80 |
| tests/acceptance/test_batch_risk.py:81 | `Usage: x.py` | tests/acceptance/test_batch_risk.py:81 |
| tests/acceptance/test_batch_risk.py:82 | docstring mentions `batch-risk.sh` | tests/acceptance/test_batch_risk.py:82 |
| tests/acceptance/test_batch_risk.py:83 | `chmod 0755 scripts/batch-risk.py` | tests/acceptance/test_batch_risk.py:83 |
| tests/acceptance/test_batch_risk.py:85 | `__main__` exits 1 | tests/acceptance/test_batch_risk.py:85 |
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

## Codegen, build, lint

No codegen or build command is set. Lint and unit were last run in implementer-5; this pass only added one assertion to a test file, and I did not rerun them.

## Invariant check

Unchanged from implementer-5; this pass touches only one test assertion.

## Unverified assumptions added

None.

## Defects fixed / out-of-scope findings

None.

## Verdict
verdict: needs_review
tip: 1dd6bcddb48fb2b504f5467d430703f92dab3c8e
