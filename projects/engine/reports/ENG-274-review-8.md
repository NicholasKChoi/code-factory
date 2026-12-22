# ENG-274 review 8 (rework 1)

Branch `eng-274-port-required-checks`, tip `a9c25b609747b31fb0548924447a1386bc887e6e`, base `origin/main` c4a1099 (not stacked). Scratch `review-eng-274-port-required-checks`. This gate bounced tip `09d589a` in review 6, and that rework was not text-only. I reviewed the delta `09d589a..a9c25b6` (one commit, two test files) against review 6's Required fixes. I re-checked criterion 4, which those fixes cover, and the Bar for every test in the two changed files. Review 6 already reviewed the rest of the branch in full, and the delta touches no production file.

## Blocking findings

None.

## Required fixes landed

1. `tests/acceptance/test_ci_wait.py`: `RequiredChecksCallTest.stub_calls(d)` (`:168-173`) returns `[]` when `<d>/args` is missing, and otherwise the file's lines. Both tests of the class use it (`:181`, `:188`). The exit-5 test asserts `self.stub_calls(d) == [repr([self.s.factory])]` (`:188`). This is placed after the returncode assertion and before the no-gh assertion, as directed. Under the base call line (`bash .../required-checks.sh`) the stub never runs, so the value is `[]` and not one entry, and the assertion fails. **Landed.**
2. `tests/acceptance/test_checks_evidence.py`: the same helper (`:274-279`) is used by both tests (`:287`, `:298`). The exit-5 test asserts exactly `[repr([self.s.factory])]` (`:298`). That is one entry, which is correct: `checks-evidence.sh` exits 5 before it runs its ci-wait copy. **Landed.**
3. Claim rows: implementer report 7 adds `claim test_ci_wait.py:183 "of the py"` with failing line `:188`, and `claim test_checks_evidence.py:291 "of the py"` with failing line `:298`. Each break is the base call line, and each failing line is the new stub-calls assertion. I checked every `file:line` in report 7 against the tip, and all of them match.

The delta changes nothing else. The first test of each class now reads the args file through the helper. A missing file then fails on the assertion (`[]` vs the expected list) and not on `FileNotFoundError`. The assertions are otherwise unchanged.

## Acceptance criteria

1. Model loads, passes on sh and py, exits 0/2/5 each used, and the test that the `.sh` is gone: **pass** (review 6; not touched by the delta).
2. `test_required_checks.py` runs against the `.py` with its assertions kept: **pass** (review 6; not touched).
3. A trailing-slash argument keeps `//REPO.md`: **pass** (review 6; not touched).
4. Callers take the names from `required-checks.py`, with the exit-5 behavior: **pass**. Both exit-5 tests now assert that the stub was called once with the factory dir. They fail at the base, where the call line runs a missing `.sh` and the args file stays empty. The other assertions in each test pin exit 5 and no gh call. In checks-evidence, they also pin the stdout naming `autoMerge.requiredChecks` and `REPO.md`.
5. Existing `requiredChecks` cases keep their assertions and pass: **pass**. The delta edits only the two classes the branch added. The implementer ran both modules green: 10 and 14 passed.
6. The `.sh` is gone, and the headers and docstring name the `.py`: **pass** (review 6; no production file changed).
7. load_budget, allow_coverage, `commands.lint`, and the full suite pass: **pass**. I ran `commands.lint` in the scratch: exit 0, shellcheck ran, 20 + 8 tests OK, migration-check OK. For the full suite I rely on the implementer's record: report 5 ran the full suite, and report 7 re-ran only the two changed modules, which is enough for a test-only delta.
8. No INVARIANTS.md regressions: **pass**.

## Invariants

- Merging stays gated (`scripts/**`): **holds**. The delta changes no script. The new assertions make the tests stricter: each exit 5 must now come from the `.py` call.

## Mutation record

`mutation-items.sh check <task checkout> origin/main ENG-274-implementer-5.md ENG-274-implementer-7.md` printed only the skip note for `models/required-checks.json` (unrecognized kind), and it reported no missing item row and no stale hash. No acceptance-test report exists for this ticket, so I passed no `--skip-hash` and no `--skip-item`. By reading, each failing line in report 7 is the item's own assertion, and both "of the py" claim rows point at the new stub-calls assertion.

## Bot reconciliation

REPO.md has no `reviewBot` block, so I skipped this section.

## Non-blocking notes

- `stub_calls` and `STUB_REQUIRED` are now each copied in both `test_ci_wait.py` and `test_checks_evidence.py`. Two copies is under the threshold. If a third caller appears, they could move to `fixture.py`.
- Review 6's notes still stand: the "one call" test name in checks-evidence, and the wording in `run-pass.py:30`.

## Coverage

I reviewed `git diff 09d589a..a9c25b6`: `tests/acceptance/test_ci_wait.py` and `tests/acceptance/test_checks_evidence.py`, plus the surrounding classes, the stub, and the call order. I checked every test in those two files' branch diff against the Bar. I ran `commands.lint`. I skipped UI inspection: there is no browser UI and `commands.preview` is empty. LSP was not available. Per the role, I ran no acceptance tests.

## Verdict

verdict: APPROVE
tip: a9c25b609747b31fb0548924447a1386bc887e6e
