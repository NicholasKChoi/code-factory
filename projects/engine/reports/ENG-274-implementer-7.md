# ENG-274 implementer report 7 (rework 1)

- Ticket ENG-274, branch `eng-274-port-required-checks`, tip `a9c25b609747b31fb0548924447a1386bc887e6e`, checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-274-port-required-checks`.
- Checkout reused as is; no `checkout.sh task` call this pass, so no own-commit check applies. Prior tip `09d589afaca61840b63883c801f89d695ae1b562` is the parent of the new commit.

## Files touched

- `tests/acceptance/test_ci_wait.py`: `RequiredChecksCallTest.stub_calls(d)` returns the stub's recorded args, `[]` when the file is missing; both tests use it; the exit-5 test asserts the stub recorded exactly `[repr([factory])]`.
- `tests/acceptance/test_checks_evidence.py`: the same helper in its `RequiredChecksCallTest`; the exit-5 test asserts exactly one recorded call with the factory dir.

Required fixes: both items done (ticked in substance; the ticket file is not edited by the implementer).

## Tests run

- `python3 -m unittest discover -s tests/acceptance -p test_ci_wait.py`: 10 passed.
- `... -p test_checks_evidence.py`: 14 passed.
- Invariant encoded: the exit-5 path calls the `.py` stub (not a missing `.sh`) once with the factory dir only, then exits 5 with no gh call.
- No pre-existing test edited. No acceptance spec file added. Lint: `py_compile` of both files passes; no production file changed.
- Doc claims: none added. Pinned outputs: none. Not a Bug ticket.

## Mutation checks

`mutation-items.sh` line: `at a9c25b609747b31fb0548924447a1386bc887e6e 60af4e69d07c0182`. `models/required-checks.json` is skipped by that script (unrecognized kind). Breaks ran in the `mutate-ENG-274` scratch (stdlib only, no install or codegen). `tree-record.sh` of the task checkout before: empty listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`; after: identical. Scratch removed.

| item | break | failing line |
|------|-------|--------------|
| tests/acceptance/test_required_checks_model.py:103 | restore `scripts/required-checks.sh` | test_required_checks_model.py:104 |
| claim test_required_checks_model.py:103 "the live .sh is gone" | same break | test_required_checks_model.py:104 |
| tests/acceptance/test_required_checks_model.py:104 | restore `required-checks.sh` | test_required_checks_model.py:104 |
| tests/acceptance/test_required_checks.py:91 | `required-checks.py:main` usage text `<dir>` or `.sh` | test_required_checks.py:91 |
| tests/acceptance/test_ci_wait.py:175 | `ci-wait.sh:54` reverted to `bash .../required-checks.sh` (base behavior) | test_ci_wait.py:179 |
| claim test_ci_wait.py:175 "the names come from the py" | `ci-wait.sh` prints `x, ` instead of the waiting names | test_ci_wait.py:180 |
| claim test_ci_wait.py:175 "one call" | `ci-wait.sh:54` preceded by a second `.py` call | test_ci_wait.py:181 |
| claim test_ci_wait.py:175 "with the factory dir" | `"$factory/"` passed at line 54 | test_ci_wait.py:181 |
| tests/acceptance/test_ci_wait.py:179 | `mapfile` line replaced by `true` (names dropped, returns 0 not 124) | test_ci_wait.py:179 |
| tests/acceptance/test_ci_wait.py:180 | printed list `x, ` | test_ci_wait.py:180 |
| tests/acceptance/test_ci_wait.py:181 | second `.py` call | test_ci_wait.py:181 |
| tests/acceptance/test_ci_wait.py:183 | `ci-wait.sh:54` reverted to `bash .../required-checks.sh` | test_ci_wait.py:188 |
| claim test_ci_wait.py:183 "of the py" | `ci-wait.sh:54` reverted to `bash .../required-checks.sh` (stub never called, `[]` vs one entry) | test_ci_wait.py:188 |
| claim test_ci_wait.py:183 "exits 5" | `exit 1` at line 55 | test_ci_wait.py:187 |
| claim test_ci_wait.py:183 "before any gh call" | `gh pr checks` call before `exit "$CONFIG"` | test_ci_wait.py:189 |
| tests/acceptance/test_ci_wait.py:187 | `exit 1` | test_ci_wait.py:187 |
| tests/acceptance/test_ci_wait.py:188 | revert to `bash .../required-checks.sh` | test_ci_wait.py:188 |
| tests/acceptance/test_ci_wait.py:189 | gh call before exit | test_ci_wait.py:189 |
| tests/acceptance/test_checks_evidence.py:281 | `checks-evidence.sh:38` reverted to `bash "$scripts/required-checks.sh"` | test_checks_evidence.py:285 |
| claim test_checks_evidence.py:281 "the names come from the py" | printed missing name `x` | test_checks_evidence.py:286 |
| claim test_checks_evidence.py:281 "one call" | an extra `.py` call before line 38 | test_checks_evidence.py:289 |
| claim test_checks_evidence.py:281 "with the factory dir" | `"$factory/"` passed | test_checks_evidence.py:289 |
| tests/acceptance/test_checks_evidence.py:285 | revert line 38 to `bash .../required-checks.sh` | test_checks_evidence.py:285 |
| tests/acceptance/test_checks_evidence.py:286 | missing name `x` | test_checks_evidence.py:286 |
| tests/acceptance/test_checks_evidence.py:289 | extra call, or `$factory/` | test_checks_evidence.py:289 |
| tests/acceptance/test_checks_evidence.py:291 | `checks-evidence.sh:38` reverted to `bash "$scripts/required-checks.sh"` | test_checks_evidence.py:298 |
| claim test_checks_evidence.py:291 "of the py" | `checks-evidence.sh:38` reverted to `bash "$scripts/required-checks.sh"` (stub never called, `[]` vs one entry) | test_checks_evidence.py:298 |
| claim test_checks_evidence.py:291 "exits 5" | `exit 1` at line 40 | test_checks_evidence.py:295 |
| claim test_checks_evidence.py:291 "before any gh call" | `gh pr view` before exit | test_checks_evidence.py:299 |
| tests/acceptance/test_checks_evidence.py:295 | `exit 1` | test_checks_evidence.py:295 |
| tests/acceptance/test_checks_evidence.py:296 | message without `autoMerge.requiredChecks` | test_checks_evidence.py:296 |
| tests/acceptance/test_checks_evidence.py:297 | message names `/X` not `/REPO.md` | test_checks_evidence.py:297 |
| tests/acceptance/test_checks_evidence.py:298 | revert line 38 to `bash .../required-checks.sh` | test_checks_evidence.py:298 |
| tests/acceptance/test_checks_evidence.py:299 | `gh pr view` before exit | test_checks_evidence.py:299 |

Model rows (py impl, break in `required-checks.py`; unchanged this pass, from report 5, whose model file and `required-checks.py` are untouched since):

| rows | break | failing check |
|------|-------|---------------|
| `absent-factory-slash`, `unreadable-factory-slash` (the stated choice: keep the string `/REPO.md` append) | `os.path.join(argv[1], "REPO.md")` (the rejected alternative) | stderr `//REPO.md` pattern |
| `absent-factory`, `absent-factory-slash` | a missing file returns an empty list | exit code 5 |
| `unreadable-factory`, `unreadable-factory-slash` | a directory returns an empty list | exit code 5 |
| `no-block-factory`, `no-block-factory-slash` | an absent block returns `["x"]` | stdout line count |
| `empty-list-factory`, `empty-list-factory-slash` | an empty flow list returns `["x"]` | stdout line count |
| `flow-list-factory`, `flow-list-factory-slash` | `sorted(...)` on the flow list | stdout line 1 |
| `block-list-factory`, `block-list-factory-slash` | block list reversed | stdout line 1 |
| `malformed-factory`, `malformed-factory-slash` | `fail` exits 1 | exit code 5 |
| `no-arg` | usage check `len(argv) > 2 or ...` | exit code 2 |
| `two-args` | `len(argv) < 2` | exit code 2 |
| `empty-arg` | empty-argument check removed | exit code 2 |
| all usage rows | usage `return 1` | exit code 2 |
| all usage rows | usage text changed | stderr usage pattern |

## Build, lint, codegen

No codegen. Production code unchanged this pass; `py_compile` of the two edited files passes. The full lint and acceptance suite were not rerun (only two test files changed, both run green).

## Invariant check

Merging stays gated: upheld; no production file touched.

## Unverified assumptions added

none

## Defects fixed / Out-of-scope findings

none

## Verdict
verdict: needs_review
tip: a9c25b609747b31fb0548924447a1386bc887e6e
