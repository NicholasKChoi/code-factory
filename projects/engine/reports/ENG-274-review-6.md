# ENG-274 review 6

Branch `eng-274-port-required-checks`, tip `09d589afaca61840b63883c801f89d695ae1b562`, base `origin/main` c4a1099 (not stacked). Full review (first review of this ticket). Scratch `review-eng-274-port-required-checks`.

## Blocking findings

1. `tests/acceptance/test_ci_wait.py:177` - test - `test_exit_5_of_the_py_exits_5_before_any_gh_call` claims the exit 5 comes from the `.py`, but its assertions (`:181` returncode 5, `:182` no gh call) never check that the stub ran. At the base, `ci-wait.sh:54` runs `bash <copy dir>/required-checks.sh`, which does not exist in the copy dir. bash exits 127, the `if !` branch exits 5, and no gh call is made, so the test passes at the base. That breaks criterion 4 ("These fail at the base, which calls `required-checks.sh` and so finds no stub"). The mutation record has no claim row for "of the py" (it has rows only for "exits 5" and "before any gh call"), so this name claim has no failing assertion. Any call line that fails for any reason (wrong file name, wrong interpreter) also passes. Direction: after the returncode assertion, assert that the stub recorded exactly one call with the factory dir: `self.assertEqual(<args lines>, [repr([self.s.factory])])`. Read the args file through a small class helper that returns `[]` when `os.path.join(d, "args")` does not exist (use it in both tests of the class), so the failure is an assertion and not a `FileNotFoundError`. Precondition: `scripts_dir()` makes a fresh dir, so no args file exists before the run. Production change it fails on: `scripts/ci-wait.sh:54` reverted to `bash "$(dirname "${BASH_SOURCE[0]}")/required-checks.sh" "$factory"`. The asserted value is `[]` under that break and `[repr([factory])]` at the tip. Record that break as the claim row for "of the py".
2. `tests/acceptance/test_checks_evidence.py:285` - test - same gap. `test_exit_5_of_the_py_exits_5_before_any_gh_call` asserts exit 5 (`:289`), the stdout naming `autoMerge.requiredChecks` and `REPO.md` (`:290`-`:291`), and no gh call (`:292`). The base's `checks-evidence.sh:38` `bash "$scripts/required-checks.sh"` fails with 127 in the copy dir and prints the same line, so all four assertions pass at the base, and the "of the py" claim has no claim row. Direction: assert the args file (missing file read as `[]`, same helper) equals `[repr([self.s.factory])]`. That is one entry: checks-evidence exits 5 before it runs ci-wait. Production change it fails on: `scripts/checks-evidence.sh:38` reverted to `bash "$scripts/required-checks.sh" "$factory"`. The value is `[]` under that break and `[repr([factory])]` at the tip. Record it as the claim row.

## Acceptance criteria

1. Model loads, passes on sh (archived) and py, exits 0/2/5 each used, test that the `.sh` is gone: **pass**. `required-checks.json` has 7 states and 5 inputs. Its 14 transitions plus 3 wildcard usage rows cover all 35 pairs. Exit 5 is used by the absent, unreadable, and malformed rows, exit 0 by the list rows, and exit 2 by the usage rows. `origin.commit` c4a1099df1b3... is the base tip. `ModelOriginTest.test_the_live_required_checks_sh_is_gone` (`test_required_checks_model.py:103-104`) does the check. The implementer's run shows 35 OK for both impls. `modelcheck._sh_path` uses the archive once the live `.sh` is gone.
2. `test_required_checks.py` runs against the `.py`, assertions kept, usage names `required-checks.py`: **pass**. The diff changes only the docstring, `SCRIPT`, the `python3` interpreter (both call sites), and the usage text, which is the ticket's rule. The module body is the heredoc unchanged except that `import re, sys` became two lines. The behavior matches by reading.
3. A trailing-slash argument keeps `//REPO.md`: **pass**. `required-checks.py:124` uses `argv[1] + "/REPO.md"`. The model rows `absent-factory-slash` and `unreadable-factory-slash` pin `\S+//REPO\.md` on both impls. The `os.path.join` break is recorded as failing them.
4. Callers take the names from `required-checks.py`, and the exit-5 behavior: **fail**. The first test in each new class checks the call, the argument, and the printed name, and fails at the base (exit 5, not 124). The exit-5 tests pass at the base and do not check the stub was called (findings 1 and 2). The call lines (`ci-wait.sh:54`, `checks-evidence.sh:38`) are correct and keep the `if !` branch, the exit-5 mapping, and the failure output.
5. Existing `test_ci_wait`, `test_checks_evidence`, `test_open_pr`, and `test_run_pass` cases unchanged and passing: **pass** on the record. The diff only adds classes and imports to the two test files. The implementer ran the full suite (102/103, with the failing module fixed in 0af1572 and re-run). The later commits touch only those two test files, which were re-run.
6. The `.sh` is gone, and the headers and docstring name the `.py`: **pass**. `ci-wait.sh:6`, `:20`, `checks-evidence.sh:7`, `:17`, and `run-pass.py:30` read `required-checks.py`. `git grep required-checks.sh` finds only migration 014's own usage text, which is out of scope.
7. load_budget, allow_coverage, `commands.lint`, and the full suite pass: **pass**. I ran `commands.lint` in the scratch: exit 0, shellcheck present, 20 + 8 tests OK, migration-check OK. The full-suite result is the implementer's record. The edited tests are listed.
8. No INVARIANTS.md regressions: **pass** (see below).

## Invariants

- Merging stays gated (`scripts/**`): **holds**. `required-checks.py` reads only REPO.md and makes no gh call. The output, stderr, and exits are the `.sh`'s over all model rows. Both callers still exit 5 before any gh call, so a config error never reads as qualified.
- Every other invariant's `Paths:` is untouched by the diff.

## Spec checklist

- Key surfaces: no field or surface renamed (`autoMerge.requiredChecks` unchanged).
- Scope: nothing out of scope implemented (no allow-table, migration, or parsing change, and ci-wait and checks-evidence change only at the call line and comments). No open question was answered with an invented constant.
- Naming: fine. No gh pr create, ready, or merge call was added.

## Mutation record

`mutation-items.sh check <task checkout> origin/main ENG-274-implementer-5.md` printed only the skip note for `models/required-checks.json` (an unrecognized kind). The model's rows are covered by the record's model-row table. There was no stale hash or missing item row. By reading, each failing `file:line` is the item's own assertion. The claim rows are complete except "of the py" in both exit-5 tests (findings 1 and 2). No acceptance-test report exists for this ticket, so I used no `--skip-hash`.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Non-blocking notes

- `STUB_REQUIRED` is copied word for word into `test_ci_wait.py:34` and `test_checks_evidence.py:249`. Two copies is under the three-block threshold, but it could live in `fixture.py` if a third caller appears.
- The checks-evidence test's name says "one call" but asserts two (`:283`). The comment explains that checks-evidence makes one and its ci-wait copy makes the other, and the record's extra-call break fails it, so the claim is checked. A name like "...one call per script..." would read more accurately.
- `run-pass.py:30` says requiredChecks is read "by ci-wait.sh through required-checks.py". checks-evidence.sh reads it too. That was already true before this diff, and the sentence changed only the name.

## Coverage

Reviewed every file in `git diff origin/main...HEAD`: `scripts/required-checks.py` (against `origin/main:scripts/required-checks.sh`), `scripts/ci-wait.sh`, `scripts/checks-evidence.sh`, `scripts/run-pass.py`, `tests/acceptance/models/required-checks.json`, `tests/acceptance/test_required_checks_model.py`, `test_required_checks.py`, `test_ci_wait.py`, and `test_checks_evidence.py`. I compared them against `modelcheck.py`, `test_allow_model.py`, and `fixture.py` `Scratch.run`. I applied the REPO.md checklist sections Every diff and Scripts (each git command and destructive step: the diff has none). No REPO.md field or template changed, so no migration is needed. Section 3 was skipped (no review bot). UI inspection was skipped: no browser UI, and `commands.preview` is empty. LSP was not available. Per the role, I ran no acceptance tests.

## Required fixes

- [ ] tests/acceptance/test_ci_wait.py:177 - In `test_exit_5_of_the_py_exits_5_before_any_gh_call`, assert that the stub recorded exactly `[repr([self.s.factory])]`. Read the args file through a class helper that returns `[]` when `<d>/args` is missing, and use it in both tests of the class. This fails when `scripts/ci-wait.sh:54` is reverted to `bash .../required-checks.sh` (`[]` vs one entry). Add that break as the claim row for "of the py".
- [ ] tests/acceptance/test_checks_evidence.py:285 - In `test_exit_5_of_the_py_exits_5_before_any_gh_call`, assert that the stub recorded exactly `[repr([self.s.factory])]` (one entry: checks-evidence exits before ci-wait), with a missing args file read as `[]`. This fails when `scripts/checks-evidence.sh:38` is reverted to `bash "$scripts/required-checks.sh"`. Add that break as the claim row for "of the py".

## Verdict

verdict: REQUEST_CHANGES
tip: 09d589afaca61840b63883c801f89d695ae1b562
text-only: no
