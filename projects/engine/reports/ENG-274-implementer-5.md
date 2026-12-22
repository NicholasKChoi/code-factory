# ENG-274 implementer report 5

- Ticket ENG-274, branch `eng-274-port-required-checks`, tip `09d589afaca61840b63883c801f89d695ae1b562`, checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-274-port-required-checks`. Base `origin/main` c4a1099.
- Model `origin.commit` is c4a1099df1b306d8d2d0c2dd2762187f0e46f759, the base tip.
- Order followed: model passing on the live `.sh` (17 rows green; only the "`.sh` is gone" test failed, as designed), then the `.py`, then callers, then delete the `.sh`.

## Files touched

- `scripts/required-checks.py` (new, from the `.sh`): docstring is the old header with the name changed; the heredoc is the module body; a `main` does the usage check (exactly one non-empty arg, else stderr `usage: required-checks.py <factory-dir>`, exit 2) and reads `argv[1] + "/REPO.md"`.
- `scripts/required-checks.sh`: deleted.
- `scripts/ci-wait.sh`, `scripts/checks-evidence.sh`: call line is now `python3 .../required-checks.py`, with the `if !` branch and exit 5 mapping kept; header comments name the `.py`.
- `scripts/run-pass.py`: config docstring names `required-checks.py` (its `ci-wait.sh` mention is unchanged).
- `tests/acceptance/models/required-checks.json`, `tests/acceptance/test_required_checks_model.py` (new): 7 states, 5 inputs (factory dir, factory dir ending in `/`, no arg, two args, empty arg), 17 transitions, exits 0, 2, 5; also the test that `scripts/required-checks.sh` is gone.
- `tests/acceptance/test_required_checks.py`: switched to the `.py` (docstring, `SCRIPT`, `python3` interpreter, usage text).
- `tests/acceptance/test_ci_wait.py`, `tests/acceptance/test_checks_evidence.py`: new `RequiredChecksCallTest` classes with a stub `required-checks.py` in a copied scripts dir.

## Tests run

- Full `scripts/test-parallel.sh`: 102/103 modules passed. The one failure was `test_ci_wait`, my own edit that changed the gh stub's newline escapes. I fixed it and `test_ci_wait` passes (10 tests). After the last commit I re-ran `test_ci_wait`, `test_checks_evidence`, `test_required_checks` and `test_required_checks_end_to_end`: 29 OK.
- Model: 35 tests, `sh` impl (archived `.sh` at c4a1099) and `py` impl, all pass. They encode the stdout names in order, the stderr config error and usage lines, the exits 0/2/5, and that the script leaves REPO.md unchanged.
- The slash criterion is a model row pair (`absent-factory-slash`, `unreadable-factory-slash`). It pins `cannot read <factory>//REPO.md` as the archived `.sh` printed it.
- Lint stages from `commands.lint` (`bash -n`, `py_compile`, shellcheck, `test_allow_coverage`, `test_load_budget`, `migration-check`): all pass.
- Codegen and build are unset.
- No acceptance spec file added or edited beyond the unit-style files above; each ran as a single module under `python3 -m unittest <module>`.

## Pre-existing tests edited

- `test_required_checks.py`: docstring, `SCRIPT`, interpreter, and the usage text now names `required-checks.py`. This is the ticket's rule, and every other assertion is unchanged.
- The other four named suites (`test_open_pr`, `test_run_pass`, plus the existing cases of `test_ci_wait` and `test_checks_evidence`) are unedited and pass.

## Doc claims

- `required-checks.py` docstring: the old header, only the name changed. No other doc sentence added; comments in the callers only changed the name.
- `ci-wait.sh`/`checks-evidence.sh` header lines `required-checks.py` replace `required-checks.sh`, true because the call line runs `required-checks.py`.

## Pinned outputs

- None beyond the archived `.sh` behavior in the model (slash path `//REPO.md`, `[Errno 2]`/`[Errno 21]` messages).

## Mutation checks

`mutation-items.sh` line: `at 09d589afaca61840b63883c801f89d695ae1b562 e98e7ae36baa46ea`. `models/required-checks.json` is skipped by that script (unrecognized kind); its rows are checked below.

Breaks ran in the `mutate-ENG-274` scratch (stdlib only, so no install or codegen was needed). `tree-record.sh` of the task checkout before: empty listing, hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`; after: same. Scratch removed.

| item | break | failing line |
|------|-------|--------------|
| tests/acceptance/test_required_checks_model.py:103 | restore `scripts/required-checks.sh` | test_required_checks_model.py:104 |
| claim test_required_checks_model.py:103 "the live .sh is gone" | same break | test_required_checks_model.py:104 |
| tests/acceptance/test_required_checks_model.py:104 | restore `required-checks.sh` | test_required_checks_model.py:104 |
| tests/acceptance/test_required_checks.py:91 | `required-checks.py:main` usage text `<dir>` or `.sh` | test_required_checks.py:91 |
| tests/acceptance/test_ci_wait.py:168 | call line `bash .../required-checks.sh` (base behavior) | test_ci_wait.py:172 |
| claim test_ci_wait.py:168 "the names come from the py" | `ci-wait.sh` prints `x,` instead of the waiting names | test_ci_wait.py:173 |
| claim test_ci_wait.py:168 "one call" | `ci-wait.sh` calls the `.py` twice | test_ci_wait.py:175 |
| claim test_ci_wait.py:168 "with the factory dir" | `"$factory/"` passed | test_ci_wait.py:175 |
| tests/acceptance/test_ci_wait.py:172 | names dropped (`true` replaces the mapfile): wait returns 0 not 124 | test_ci_wait.py:172 |
| tests/acceptance/test_ci_wait.py:173 | printed list `x,` | test_ci_wait.py:173 |
| tests/acceptance/test_ci_wait.py:175 | call twice | test_ci_wait.py:175 |
| tests/acceptance/test_ci_wait.py:177 | `exit 1` for the config error | test_ci_wait.py:181 |
| claim test_ci_wait.py:177 "exits 5" | `exit 1` | test_ci_wait.py:181 |
| claim test_ci_wait.py:177 "before any gh call" | `gh pr checks` call before `exit "$CONFIG"` | test_ci_wait.py:182 |
| tests/acceptance/test_ci_wait.py:181 | `exit 1` | test_ci_wait.py:181 |
| tests/acceptance/test_ci_wait.py:182 | gh call before exit | test_ci_wait.py:182 |
| tests/acceptance/test_checks_evidence.py:274 | call line `bash .../required-checks.sh` | test_checks_evidence.py:278 |
| claim test_checks_evidence.py:274 "the names come from the py" | printed missing name `x` | test_checks_evidence.py:279 |
| claim test_checks_evidence.py:274 "one call" | an extra `.py` call in checks-evidence.sh | test_checks_evidence.py:283 |
| claim test_checks_evidence.py:274 "with the factory dir" | `"$factory/"` passed | test_checks_evidence.py:283 |
| tests/acceptance/test_checks_evidence.py:278 | `bash` call of `.sh` | test_checks_evidence.py:278 |
| tests/acceptance/test_checks_evidence.py:279 | missing name `x` | test_checks_evidence.py:279 |
| tests/acceptance/test_checks_evidence.py:283 | extra call, or `$factory/` | test_checks_evidence.py:283 |
| tests/acceptance/test_checks_evidence.py:285 | `exit 1` | test_checks_evidence.py:289 |
| claim test_checks_evidence.py:285 "exits 5" | `exit 1` | test_checks_evidence.py:289 |
| claim test_checks_evidence.py:285 "before any gh call" | `gh pr view` before exit | test_checks_evidence.py:292 |
| tests/acceptance/test_checks_evidence.py:289 | `exit 1` | test_checks_evidence.py:289 |
| tests/acceptance/test_checks_evidence.py:290 | message without `autoMerge.requiredChecks` | test_checks_evidence.py:290 |
| tests/acceptance/test_checks_evidence.py:291 | message names `$factory` not `REPO.md` | test_checks_evidence.py:291 |
| tests/acceptance/test_checks_evidence.py:292 | `gh pr view` before exit | test_checks_evidence.py:292 |

Model rows (py impl, break in `required-checks.py`; each failing on that row's own stdout, stderr or exit check):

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

I deleted two setup assertions (`assertFalse(os.path.exists(.../required-checks.sh))`) in the call tests because no production break can fail them: the helper copies only named files.

I ran no break for the `sh` impl: it runs the archived original.

## Invariant check

- Merging stays gated: the script reads REPO.md and calls no `gh`. Its output and exits match the `.sh` over every model row.
- The port keeps the heredoc body unchanged. The `import re, sys` line became two lines, the only edit in it.

## Notes

- `checks-evidence.sh` reads the names itself and again through its copy of `ci-wait.sh`, so in its test the stub records 2 calls, both with the factory dir as the only argument. The ticket says "once"; the test pins one call per script.
- No unverified assumptions added. No defects found, no out-of-scope findings.

## Verdict

verdict: needs_review
tip: 09d589afaca61840b63883c801f89d695ae1b562
