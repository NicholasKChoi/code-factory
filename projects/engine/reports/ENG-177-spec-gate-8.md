# ENG-177 spec gate 8

ticket-lint with `--spec` at `origin/main` exits 0 with no errors or warnings. I read the ticket and the earlier reports spec-gate-4, review-6, and ticket-7. I did not re-read the code at base, because the re-spec changes touch only the concurrency term, the header wording, and the test evidence.

## Prior gaps (spec-gate-4 and review-6)

- spec-gate-4 had no gaps, and its two notes still hold. Criterion 4 now runs `test_verdict`, not the test file itself.
- review-6 spec gap, the concurrency non-PR term: closed. Scope now keys the group on `github.run_id` for non-PR events, and states why (a pending run in a shared group gets cancelled). Criterion 6 fails when the non-PR term is a ref. The unverified assumption lists the `run_id` uniqueness and the live criterion 7 covers pending and running main runs.
- review-6 finding 3, the script header: closed. Scope gives the required first-line wording, and the rest of the sentence is left as written.
- review-6 finding 2, the break evidence for subTest rows: closed by criterion 9, which requires one recorded failing break per row or assertion.
- review-6 non-blocking note, 1,176 subprocess starts: closed. Scope requires in-process loading for the shard-cover test, with a subprocess kept only for the argument, exit-code, and unittest-invocation cases.

## Checks

- Grounded scope: unchanged from gate 4. The new files are marked new, and the branch work exists.
- Testable criteria: the shard, workflow text, and invocation criteria are all test-checkable and state rules, not counts. Criteria 7 and 8 are live measurements the implementer records, which fits the CI behavior they confirm. Criterion 9 is a process record on the implementer's report, which review checks. It is not a claim about code.
- Open questions: none.
- Invariants: "Merging stays gated" is listed. The new shard checks still go through `ci-wait.sh` (per review-6).
- Risk: `standard` is right. No `criticalPaths` symbol is touched.
- On merge: a single well-formed item.
- Docs: REPO.md CI behavior is under `On merge`. No other doc names `ci.yml`.
- Item 17: the ticket adds no exception against a rule stated elsewhere.
- Chore type: no rendered output, message, or assertion changes.

## Notes

- The new matrix checks gate merges only if branch protection requires them. The ticket puts branch protection out of scope.

## Verdict
verdict: READY
