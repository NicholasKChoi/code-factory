# ENG-229 review 8

Branch `eng-229-lint-structure-claim-warning`, tip `fd496d897c46e3589fae598d1720f53598d1bab7`, base `origin/main`. This is a delta re-review of the rework for my own bounce of tip 394f399 (review 6). The delta is `394f399..fd496d8`, one commit that touches only `tests/acceptance/test_ticket_lint_spec.py`.

## Blocking findings

none

## Required fix check (review 6)

- tests/acceptance/test_ticket_lint_spec.py:185 (now :187): met.
  - The "observable behavior" name claim now has a claim row in implementer-7. The break widens `scripts/ticket-lint.py:91` to `\bimports?\b`, and it fails :193 on the row `a module loads while a forbidden import throws`.
  - The row `the two tickets share the same file` has the dictated row-3 widening, which fails :193.
  - Both `shares a file with` rows have a break: the code-noun discriminator is dropped, and :193 fails.
  - The row `the outputs of `f` and `g` agree on a table of inputs` was deleted, which the fix allowed.
  - The new `at` hash is quoted.
- The delta does nothing else: it drops that row and wraps the over-long tuple at :178 (the non-blocking note from review 6). No production code, assertion, or other row changed.

## Acceptance criteria

1. pass. Unchanged since review 6: the row is at :170 and the Bug record is in implementer-5.
2. pass. The families table rows are unchanged; only the line wrap moved them.
3. pass. Three things support this:
   - :187-193 still covers the `shares a file with` data rows and the observable-behavior row `a module loads while a forbidden import throws`.
   - I probed `STRUCTURE_CLAIMS` at the tip with the deleted phrasing `the outputs of `f` and `g` agree on a table of inputs`. It matches no pattern, so the behavior still holds without a test row.
   - The criterion requires a failing test only for the `shares a file with` phrasing, and that test exists.
4. pass. Unchanged (:200-201).
5. pass. Unchanged (:195-198).
6. pass. Review-checked in review 6; the docstring and agents/ticket.md are unchanged since then.
7. pass. No pre-existing assertion was edited (the branch adds tests only). `commands.lint` ran clean at the tip. I did not run `commands.acceptance` (review runs none); implementer-7 reports 64 `test_ticket*.py` tests OK.
8. pass. See invariants.

## Invariants

The delta is test-only, so the review 6 results stand: rules agree across agents (holds), merging stays gated (holds), plugin paths stay portable (holds).

## Mutation record check

- `mutation-items.sh` over the full range (origin/main..tip) prints `at fd496d897c46e3589fae598d1720f53598d1bab7 1e640d424a743750`. This equals the hash quoted in implementer-7, so the record is current. No acceptance-test report exists.
- Items :187, :192 and :193 have the implementer-7 rows, including the claim rows for "observable behavior" and "data sharing". Each row's failing line is :193, the item's own assertion.
- Items :169, :181, :183, :184, :185, :195, :197, :198, :200 and :201 match the implementer-5 rows at their line-shifted positions. Their test content and the production code are unchanged since that record (the delta only wrapped the tuple), so the rows stand.
- Whole-branch test diff: four added tests, and no pre-existing test was weakened or deleted.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## UI inspection

Not run: there is no browser UI and `commands.preview` is empty.

## Non-blocking notes

- The note from review 6 about rows 0, 1, 3 and 4 also matching data criteria still applies (for example `the cache is shared between workers`). That matching is what the spec asks for, and the rule only warns.
- Process: I removed the scratch checkout before writing this report, which is out of the required order. Nothing in the report depended on the scratch after removal.

## Coverage

- Reviewed: the delta `394f399..fd496d8` and the whole-branch diff of `tests/acceptance/test_ticket_lint_spec.py`. I ran `mutation-items.sh` over the full range.
- `commands.lint` ran with exit 0: bash -n, py_compile, shellcheck, `test_allow_coverage.py` (19 OK), and `migration-check.sh`.
- REPO.md Review checklist: the delta touches tests only, and the Every diff steps found nothing.
- Not run: `commands.acceptance` (review policy).

## Verdict
verdict: APPROVE
tip: fd496d897c46e3589fae598d1720f53598d1bab7
