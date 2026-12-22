# ENG-298: Port test-parallel.sh to test-parallel.py

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M7
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Merging stays gated (the script runs test modules and opens no PR); Rules agree across agents, State upgrades are never skipped, No owner answer is lost, Plugin paths stay portable (listed because the name search covers `commands/`, `templates/`, and `bot/`; none of them names the script at the base)
- **Unverified assumptions**: a `ModelCase` subclass can override the resolved script path (ENG-264), so the model test copies the script into a fake plugin root (`scripts/` beside `tests/acceptance/` holding stub test modules) and runs that copy under either impl, because both the `.sh` and the `.py` find the repo root from their own location; `git archive <origin.commit> scripts` holds `test-parallel.sh` at the pinned base; `python3 -m unittest <module>` run from the fake root with `PYTHONPATH=tests/acceptance` imports a stub module and a helper module that sits beside it
- **LOC estimate**: 70 (`scripts/test-parallel.py`: option parsing, module list, bounded worker pool, log capture, summary; the CLAUDE.md line about 2; the model JSON, model test, and the `.sh` deletion excluded)
- **Depends on**: ENG-264, ENG-266, ENG-268
- **On merge**: none
- **Source**: M7.1, M7.2, M7.6; `design/M7.md` Behavior rules "port of `<name>`" and Contracts "Ported script"; `plans/M7.md` row AH; owner answer Q1 (design, "Script names in other scripts' output")

## Context

`scripts/test-parallel.sh` is the local runner for the acceptance suite: one `python3 -m unittest <module>` process per `tests/acceptance/test_*.py` module, several at once, with a summary and the logs of failed modules. M7 ports each script to Python behind a state-machine model that passes on the old `.sh` and the new `.py`. Its only caller is CLAUDE.md's run instruction for the whole acceptance suite; no prompt, script, bot, hook, or other test names it, so the port changes no allow-listed call.

## Scope

Follow the plan's port recipe in this order, as the design's "One PR" rule requires.

1. **Model (passes on the live `.sh` first).** Add `tests/acceptance/models/test-parallel.json` (`script` `test-parallel`; `origin.path` `scripts/test-parallel.sh`; `origin.commit` this PR's base tip; `kind` `one-shot`; `exits` the header's 0, 1, 2) and `tests/acceptance/test_test_parallel_model.py` (one `ModelCase` subclass, `MODEL = "test-parallel"`), using the checker and builders of ENG-264. The model is total and records the `.sh` as it is, quirks included. State and input ids are the implementer's, subject to this coverage, found in `test-parallel.sh`:
   - World: a fake plugin root made by the test, holding a copy of the script under `scripts/` and stub modules under `tests/acceptance/`. States cover at least: every module passes; one or more modules fail (and the failing log has content); no `test_*.py` module at all; a non-`test_` file beside the modules.
   - Inputs cover: no arguments (default module list); explicit module names; `-j` with a valid value, with `0`, with a leading-zero value, with a non-integer, with no value; an unknown option; a named module whose file is absent (also among valid ones); `-j` repeated.
   - Output lines carry elapsed seconds, so patterns match them as a number. Concurrent completion order is not modeled: a transition with more than one module runs with `-j 1` or names modules so the asserted lines do not depend on finish order. Whatever the `.sh` does for the no-module case is recorded as observed.
   - A predicate also asserts that no `cf-test-parallel.*` temp dir remains under the test's `TMPDIR` after each call.
2. **Port.** Add `scripts/test-parallel.py` (a new file, absent at the base; `#!/usr/bin/env python3`, stdlib only). Its module docstring is the `test-parallel.sh` header with each `test-parallel.sh` changed to `test-parallel.py`. Arguments, stdout and stderr lines, exit codes, and files read and written stay as the `.sh` does them (the shell around the loop becomes Python; no heredoc to move). Behavior the header and the script fix, to keep:
   - The repo root is the script's parent's parent, found from the file's own location; usage and error messages name `test-parallel.py`.
   - `-j <jobs>` takes a positive integer without a leading zero, default the CPU count; a bad value, a missing value, or an unknown option exits 2 with the usage or error line on stderr, before any module runs. Option parsing stops at the first non-option, so a `-j` after a module name is a module name.
   - Modules: those named on the command line, in that order, else every `tests/acceptance/test_*.py` largest file first (by size, as `ls -S` orders), with `.py` stripped. A named module with no `tests/acceptance/<module>.py` exits 2 before any module runs.
   - Each module runs as `python3 -m unittest <module>` from the repo root with `PYTHONPATH=tests/acceptance`, stdout and stderr both captured into a log of its own; at most `jobs` run at once.
   - One line per module as it ends: `ok <module> <seconds>s` or `FAIL <module> <seconds>s`; then, for each failed module in the module list's order (not finish order), its whole log between `=== <module> ===` lines; then `<passed>/<total> modules passed in <seconds>s`. Exit 0 when every module passed, else 1.
   - Logs live in a temp dir made under `$TMPDIR` (`/tmp` when unset) named `cf-test-parallel.<random>`, removed on exit, on a failing run too.
3. **Switch callers and text.** Found by searching `scripts/`, `bot/`, `hooks/`, `commands/`, `references/`, `agents/`, `pipelines/`, `docs/`, `templates/`, the README, CLAUDE.md, `tests/`, and the state dir's profile files for `test-parallel` (frozen `migrations/*` excluded):
   - `CLAUDE.md`, the bullet that tells contributors how to run the whole acceptance suite: the run command becomes `python3 scripts/test-parallel.py`, and its `-j` description stays true. This is the only caller. No other prompt, doc, template, script, or test names the script at the base, so no allow-rule check-list line, allow-table entry, allow-coverage exemption, or Layouts test line changes. Re-run the search when implementing and edit every site it finds, with the rule that a mention of `test-parallel.sh` names `test-parallel.py`.
   - Per the owner's decision (design, "Script names in other scripts' output"): no other script prints or parses a line naming `test-parallel.sh` at the base, so no parser needs both forms; the implementer re-runs the search and states the result.
   - Comments in the script itself that name `ci-shard.py` and `ci.yml` stay (their module-name format and per-module command still hold).
4. **Delete `scripts/test-parallel.sh`.** The model's `origin.commit` is the PR base tip, which review checks.

**Out of scope:** `migrations/*.sh` and `.md` (frozen); the `allow` table; CLAUDE.md's `bash -n`/`shellcheck` line and CI lint (a later ticket owns the lint move); changing any behavior, including the `ls -S` tie order, the interrupt behavior, and anything the model exposes as odd (a follow-up goes to BACKLOG.md); a Python rewrite of `scripts/ci-shard.py`.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `tests/acceptance/models/test-parallel.json` loads without `ModelError`, covers every exit code the header documents (0, 1, 2) and each input family in Scope item 1, and `test_test_parallel_model.py` passes on both impls (the archived `.sh` at `origin.commit` and the live `.py`). A mutation of the `.py` that returns 0 on a failed module, or exits 1 instead of 2 for a bad `-j`, fails a model test.
- [ ] A bad `-j` (zero, a leading-zero value, a non-integer, a missing value) and an unknown option exit 2 with a stderr line naming `test-parallel.py`, and no module runs; a named module with no file exits 2 and no module runs, also when it is listed after valid modules. A test fails if an earlier module has already started.
- [ ] Default module list: with modules of different sizes plus a non-`test_` file in `tests/acceptance/`, the run lines cover exactly the `test_*.py` modules and start the largest first (observed with `-j 1`). Named modules run in the order given, not sorted.
- [ ] Concurrency cap: with `-j 2`, two modules that each wait (bounded) for the other's marker file pass, so a serial implementation fails; with `-j 1`, modules that each fail if another is running at the same time pass, so an implementation that ignores `-j` fails.
- [ ] Each module runs from the repo root with `PYTHONPATH=tests/acceptance`: a stub module that imports a helper module sitting beside it passes, and one that reads `os.getcwd()` sees the repo root; a mutation that drops either makes it fail.
- [ ] A failing module's output is reported: its stdout and stderr both appear in its log between `=== <module> ===` lines after all `ok`/`FAIL` lines, in module-list order when two modules fail and the second one finishes first, and the last line is `<passed>/<total> modules passed in <seconds>s` with exit 1. A run where all pass prints no `===` line and exits 0.
- [ ] The log directory is removed on every exit that created it: after an all-pass run and after a failing run, no `cf-test-parallel.*` entry remains under the test's `TMPDIR`; and the dir is created under `$TMPDIR` (the test sets it to a scratch dir).
- [ ] The CLAUDE.md run instruction names `test-parallel.py` and no `.sh` form (review reads it); no doc, template, or prompt names `test-parallel.sh` as a script to run (review reads the sites in Scope item 3; the wording is not runnable).
- [ ] `python3 -m py_compile scripts/test-parallel.py` passes and `test-parallel.py`'s docstring is the old header with the name changed (review reads it). `commands.lint`, `test_allow_coverage.py`, and `test_load_budget.py` pass, and existing tests keep their assertions.
- [ ] The implementer's report lists every file it edits and the result of the final `test-parallel` search.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Rework 1 - 2026-12-22 (review)
Source: reports/ENG-298-review-4.md; passed tips: none; bounced tip: fb5f3d74d12d657ed7e7dbba4edce77d8ff84c67

### Required fixes
- [ ] tests/acceptance/test_test_parallel.py:88 - Change the expected messages of the `-j 0`, `-j 01` and `-j 2x` rows (lines 88-90) to `"test-parallel.py: -j needs a positive integer, got '0'"`, `"test-parallel.py: -j needs a positive integer, got '01'"` and `"test-parallel.py: -j needs a positive integer, got '2x'"`, so that the name claim of `test_a_bad_argument_exits_2_naming_the_script_before_any_module_runs` holds on every row. Mutation-check it: replace `{NAME}` with `test-parallel.sh` at `scripts/test-parallel.py:60`. Each of the three rows must then fail at :108 (before the break, stderr `test-parallel.py: -j needs ...`; after, `test-parallel.sh: -j needs ...`). Add that break as a claim row for :97.
