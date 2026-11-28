# ENG-163 acceptance-test 9

Verdict: PASS. Tip a0f3cbcccebaaa1d92217f55211fe3c10e34cec4 (no new commit; no tests added).

## Tests written
None. The implementer's spec file `tests/acceptance/test_ticket_lint_spec.py` already covers every
observable criterion through the lint CLI, so I added nothing and rewrote nothing:
- `test_review_only_criteria_warn_per_phrasing` (7 rows): each phrasing family, mixed case, one warning per
  criterion, the criterion's own line, exit 0.
- `test_review_mention_without_review_proof_does_not_warn` (2 rows): a non-proof review mention and a test-naming criterion.
- `test_review_only_needs_spec`: no rule without `--spec`.
- `test_criteria_warnings` (existing, unchanged): `code-search` and `stale-number` still fire.
Criteria not expressible here: the ticket.md and spec-gate.md prose criteria and the CHANGELOG
criterion are reviewer-confirmed. Repo rules forbid wording tests.

## Run
`python3 -m unittest discover -s tests/acceptance -p "test_ticket_lint*.py"`: 29 tests, OK. This covers
the spec file and `test_ticket_lint_invariants.py`. I did not run the full acceptance suite. No
`acceptanceSetup` is set. Lint (`py_compile`) ran OK; the bash/shellcheck part was not run
because I changed no shell files.

## Mutation checks
Run in scratch `mutate-ENG-163` on `scripts/ticket-lint.py` (the `review-only` rule, ~line 291, plus the
call site ~line 462). A runner script applied each break, ran `test_ticket_lint_spec.py`, and
restored the file. After the last break, `git checkout` and `git diff --exit-code` returned 0. The
scratch was then removed. No provisioning was needed (stdlib only). `tree-record.sh` on the task
checkout before and after gave the same hash, `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, and the
status listing was empty both times.

| Break | Item it targets | Failing check |
|---|---|---|
| drop `checked by review` alternative | rows 1-2 | those two rows |
| `(confirms\|reads)` (drop checks) | row `review checks the wiring` | that row |
| `(confirms\|checks)` (drop reads) | row `REVIEW READS` | that row |
| `(checks\|reads)` (drop confirms) | row `reviewer confirms` | that row |
| `review` instead of `review(er)?` | row `reviewer confirms` | that row |
| `(code)` only (drop diff) | row `by reading the diff` | that row |
| `(diff)` only (drop code) | row `By Reading The Code` | that row |
| drop `(?i)` (the case-insensitive rejected alternative) | the mixed-case rows | the three mixed-case rows |
| widen pattern to any `review` (the rejected alternative) | both non-warning rows | both rows, and `reviewer confirms`, `by reading the diff`, and `By Reading The Code` |
| line `n+1` | line assertion | every row of the per-phrasing test |
| error instead of warning | `code == 0` | every row of the per-phrasing test |
| emit twice | `count == 1` | every row of the per-phrasing test |
| rule runs without `--spec` (spec_checks always called) | `test_review_only_needs_spec` | it fails; two older spec-only tests fail as well |

Every row and assertion matched a break that failed it. No survivors.

## Failures
None.
