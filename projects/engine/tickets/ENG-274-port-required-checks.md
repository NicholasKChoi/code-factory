# ENG-274: Port required-checks.sh to required-checks.py

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M7
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Merging stays gated (Paths include `scripts/**`; the script reads REPO.md and calls no `gh`, and it decides which checks must pass before Auto-merge, so its output must not change)
- **Unverified assumptions**: none
- **LOC estimate**: 110 (`scripts/required-checks.py`: the heredoc body of the `.sh` about 95 lines moves as the module body, and the argument check and exit mapping the shell did about 15; the two call lines in `ci-wait.sh` and `checks-evidence.sh` and the comment edits are a few lines; the model JSON and tests excluded)
- **Depends on**: ENG-264, ENG-266, ENG-268
- **On merge**: none
- **Source**: M7.1, M7.2, M7.6; `design/M7.md` Contracts "Ported script" and Behavior rules "port of `<name>`" (the heredoc rule); `plans/M7.md` row K and the port recipe

## Context

`required-checks.sh` prints the names that REPO.md `autoMerge.requiredChecks` requires on a PR head, and fails closed with exit 5 on a value it cannot read; Auto-merge's checks step relies on it through `ci-wait.sh` and `checks-evidence.sh`. This ticket ports it to `scripts/required-checks.py` under the M7 port recipe (model first, then the `.py`, then callers, then delete the `.sh`) with no change to what it prints or returns. Nearly all of the `.sh` is a Python heredoc, so the heredoc becomes the module body.

## Scope

Pointers are to where to look; the milestone design owns the contract names. ENG-264 (model checker) and ENG-266 (drive-loop guard) are used in their end state; ENG-268 lands first so the migration dispatch and allow rules are in place before a script is deleted.

1. **Model, on the live `.sh` first.** New `tests/acceptance/models/required-checks.json` and `tests/acceptance/test_required_checks_model.py` (`from modelcheck import ModelCase`, a class with `MODEL = "required-checks"`), written and passing on the live `scripts/required-checks.sh` before the `.py` exists. `script` is `required-checks`, `kind` is `one-shot`, `origin.path` is `scripts/required-checks.sh`, and `origin.commit` is the PR's base tip (`origin/main` when the work starts, advanced when the branch is rebased; review checks it). States, inputs, and rows are the implementer's, within these rules:
   - `exits` is `0`, `2`, and `5` (the header's three), and each is used by a row.
   - The states describe the world the script reads (the factory dir's REPO.md: for example absent, no `autoMerge` block, empty list, flow list, block list, each unreadable form); the inputs are the argument shapes (a factory dir; no argument, a second argument, and an empty argument as usage errors). The model is total over the states and inputs it declares.
   - Rows pin the stdout lines (the names, in order, or nothing) and the stderr lines (the usage line naming `{script}`, or the config error naming `autoMerge.requiredChecks`), as the existing `test_required_checks.py` cases show.
2. **`scripts/required-checks.py`** (new, stdlib only, `#!/usr/bin/env python3`, run as `python3 <path>`). The module docstring is the old `.sh` header with every `required-checks.sh` changed to `required-checks.py`, and nothing else changed. The old heredoc becomes the module body as it is. The shell around it becomes Python with the same behavior:
   - exactly one non-empty argument, else stderr `usage: required-checks.py <factory-dir>` and exit `2` (no argument, two or more, or one empty argument);
   - the REPO.md path is the argument with `/REPO.md` appended as a string, so an unreadable-file message names the same path the `.sh` printed;
   - every other exit, stdout, and stderr line is as the `.sh` produced it, including the quirks (the design's rule: a port never fixes behavior; a bug the model exposes goes to BACKLOG.md as a `[follow-up]` item).
3. **Callers**, per the port recipe:
   - `scripts/ci-wait.sh` and `scripts/checks-evidence.sh` each call `bash <dir>/required-checks.sh <factory>` today. Each call line changes to a `python3` call of the `.py` file in the same directory, with the same argument, keeping its `if ! <var>=$(...)` failure branch, its exit `5` mapping, and what each prints on failure. Nothing else in those two files changes (their own ports are separate tickets).
   - No prompt, script, bot, or hook other than these two names `required-checks` as a call: there is no allow rule to add (the `allow` table does not list it), no prompt call line, and no Python caller. Migration `014-required-checks.sh` names only its own file in its usage text and stays as it is, as does `test_required_checks_migration.py` (its glob names a migration, not this script).
   - Delete `scripts/required-checks.sh`.
   - `tests/acceptance/test_required_checks.py` switches to the `.py`: the docstring, `SCRIPT`, and the interpreter the subprocess uses (`python3`, not `bash`); every case keeps its assertions except the usage text, which names the new `.py` file (`scripts/required-checks.py`) instead of the `.sh`.
   - Docs and comments made untrue (searched over the prompt directories, the docs, the README, the templates, the scripts, the bot, the hook, CLAUDE.md, and the tests; the sites that name this script as `required-checks.sh` are these): the header comments of `ci-wait.sh` (the `--factory` description and the `Exit 5` line) and of `checks-evidence.sh` (the `<project-dir>` description and the `Exit 5` line), and the `required-checks.sh` mention in `scripts/run-pass.py`'s config docstring (only that name; its `ci-wait.sh` mention stays until `ci-wait` is ported). No doc, template, or prompt names it.
   - Messages: no other script prints a line that names `required-checks.sh` and no parser reads one, so the owner's rule on names in other scripts' output changes nothing here.
4. **Tests added.** `test_required_checks_model.py`, and a test of the two call lines (see criteria), in `test_ci_wait.py` and `test_checks_evidence.py` or beside them.

**Out of scope:** porting or editing `ci-wait` and `checks-evidence` beyond the call line and the comments above; the `allow` table; migrations (`014-required-checks.sh` and the rest); changing how `requiredChecks` is parsed or any accepted syntax.

## Diagrams

```mermaid
flowchart LR
  CW["scripts/ci-wait.sh"] -->|"python3 required-checks.py <factory-dir>: names on stdout, exit 5 on a config error"| RC["scripts/required-checks.py"]
  CE["scripts/checks-evidence.sh"] -->|"python3 required-checks.py <factory-dir>"| RC
  RC -->|"reads"| REPO["<factory-dir>/REPO.md autoMerge.requiredChecks"]
```

## Acceptance criteria

- [ ] `models/required-checks.json` loads, every row passes on the `sh` impl (the archived `.sh` at `origin.commit`, once `scripts/required-checks.sh` is gone) and on the `py` impl, `exits` is `0`, `2`, and `5`, and each is used. A test fails if `scripts/required-checks.sh` still exists, since a live copy would be run in place of the archived one. (`test_required_checks_model.py`)
- [ ] For every `requiredChecks` form the existing `test_required_checks.py` cases list (readable lists and each malformed form, including a missing REPO.md), `required-checks.py` prints the same names in the same order, or exits `5` with nothing on stdout and a stderr that names `autoMerge.requiredChecks` and the value found, and the cases keep their assertions; the usage cases (no argument, two arguments, an empty argument) exit `2` with stderr naming `required-checks.py`. (`test_required_checks.py`, run against the `.py`; they fail at the base because no `.py` exists)
- [ ] A factory dir argument that ends in `/` leaves the unreadable-file message naming the path as the argument followed by `/REPO.md`, with the slash kept, as the `.sh` printed it. (`test_required_checks.py`, or a model row; the test pins what the archived `.sh` printed)
- [ ] `ci-wait.sh` and `checks-evidence.sh` take the required names from `required-checks.py`: in a temp scripts dir holding copies of each of the two scripts and a stub `required-checks.py` that records its arguments and prints a name, and no `required-checks.sh`, each script calls the stub once with the factory dir as its only argument and acts on the printed name (ci-wait waits on or reports that name; checks-evidence reports it absent or pending); with a stub that exits `5`, `ci-wait.sh` exits `5` and makes no `gh` call, and `checks-evidence.sh` exits `5` with a stdout line that names `autoMerge.requiredChecks` and the unreadable REPO.md (the behavior, not its text) and makes no `gh` call (respec 1). These fail at the base, which calls `required-checks.sh` and so finds no stub. (`test_ci_wait.py`, `test_checks_evidence.py`)
- [ ] The existing `test_ci_wait.py`, `test_checks_evidence.py`, `test_open_pr.py`, and `test_run_pass.py` cases that read `requiredChecks` keep their assertions and pass against the live scripts with `scripts/required-checks.sh` gone.
- [ ] `scripts/required-checks.sh` does not exist (the model test's check), and the header comments of `ci-wait.sh` and `checks-evidence.sh` and the config docstring of `run-pass.py` name the `.py`, not the `.sh` (text no test runs; review reads it).
- [ ] `test_load_budget.py`, `test_allow_coverage.py`, `commands.lint`, and the full acceptance suite pass. The implementer lists every test it edits.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-12-22

- Underspecified: Scope's test bullet wrote the new `.py` name bare, and criterion 4's exit-`5` case promised a message `ci-wait.sh` does not print.
- Changed: Scope marks the new file by path; criterion 4 states the exit-`5` behavior per script (exit `5`, no `gh` call, and the `checks-evidence.sh` stdout line naming `autoMerge.requiredChecks`).
- Standing: nothing is on a branch; no code work exists yet.

## Rework 1 - 2026-12-22 (review)
Source: reports/ENG-274-review-6.md; passed tips: none; bounced tip: 09d589afaca61840b63883c801f89d695ae1b562

### Required fixes
- [ ] tests/acceptance/test_ci_wait.py:177 - In `test_exit_5_of_the_py_exits_5_before_any_gh_call`, assert that the stub recorded exactly `[repr([self.s.factory])]`. Read the args file through a class helper that returns `[]` when `<d>/args` is missing, and use it in both tests of the class. This fails when `scripts/ci-wait.sh:54` is reverted to `bash .../required-checks.sh` (`[]` vs one entry). Add that break as the claim row for "of the py".
- [ ] tests/acceptance/test_checks_evidence.py:285 - In `test_exit_5_of_the_py_exits_5_before_any_gh_call`, assert that the stub recorded exactly `[repr([self.s.factory])]` (one entry: checks-evidence exits before ci-wait), with a missing args file read as `[]`. This fails when `scripts/checks-evidence.sh:38` is reverted to `bash "$scripts/required-checks.sh"`. Add that break as the claim row for "of the py".
