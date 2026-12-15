# ENG-229 acceptance-test report

Branch eng-229-lint-structure-claim-warning, tip fd496d897c46e3589fae598d1720f53598d1bab7. No commit made.

## Tests written

None. The implementer's spec `tests/acceptance/test_ticket_lint_spec.py` already covers every criterion observable through the CLI boundary (family table, non-matches, advice text, needs `--spec`). I judged it adequate and added nothing.

## Run

One `run.sh` command: `python3 -m unittest discover -v -s tests/acceptance -p 'test_ticket_lint*.py'` (`commands.acceptanceSetup` is empty). Ran 52 tests, OK, 0 failures, 0 skipped. This covers the spec file plus the args, invariants, and siblings lint specs. The harness ran. `commands.lint` pieces (bash -n, py_compile) pass; shellcheck and the allow-coverage/migration checks were not run separately.

## Skipped tests

None.

## Mutation checks

Run in scratch `mutate-ENG-229` (provisioning: `checkout.sh scratch` only; stdlib python, no install). `tree-record.sh` on the task checkout before and after: status listing empty both times, hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times, match. The file was restored after each break, and the scratch was removed. Each break edited `scripts/ticket-lint.py`.

- Remove row 1 (`STRUCTURE_CLAIMS` is/are shared with/between): fails family test on 'the helper is shared with `f`', 'the parsers are shared between both', 'THE HELPER IS SHARED WITH `F`', and the advice test.
- Remove row 2 (`not shared`): fails family test on 'the folding is not shared'.
- Remove row 3 (shares the X): fails on '`a` shares the same helper with `f`' and '`a` shares the logic of `f`'.
- Remove row 4 (imports no): fails on 'The component imports no server-only module...'.
- Remove row 5 (does not import variants): fails on all four variants (does not, doesn't, do not, don't).
- Remove row 6 (never imports): fails on 'the module never imports `b`'.
- Remove row 7 (through a helper): fails on private and shared variants.
- Rejected alternative (named choice "code noun, not any noun") for row 3, `shares the` + any noun: fails the non-match test on 'the two tickets share the same file'.
- Rejected alternative for row 3, `shares (a|the)` + any noun + with/of: fails the non-match test on 'a sibling ticket that shares a file with the linted ticket' and 'it shares a file with the linted ticket'.
- Row 4 widened to `imports?`: fails the non-match test on 'a module loads while a forbidden import throws'.
- Row 5 widened to bare `import`: fails the same non-match row.
- Drop `re.I`: fails the family test on 'THE HELPER IS SHARED WITH `F`'.
- Rejected alternative "one warning per pattern, not per line": fails the family test with `2 != 1` on 'a test fails if the folding is not shared with `normalizeName`' and 'the helper is not shared with `f` and is shared with `g`'.
- Advice text changed to 'rewrite it': fails `test_structure_claim_message_gives_the_advice`.
- 'describes how code is organized' replaced: fails the same test on its first assertion.
- Rule run without `--spec`: fails `test_structure_claim_needs_spec` (also double-warns in the family test).

Every row and claimed case is matched by a break that failed it. Not exercised: the non-match row 'a test covers it' style rows beyond those above are covered by the same break set. The non-match tests also cover 'observable behavior' via the 'forbidden import throws' row.

## Failures

None.

## Criteria not expressible

Criterion 6 (docstring entry, `agents/ticket.md` bullet) is review-checked text, as the ticket states.

## Verdict
verdict: PASS
tip: fd496d897c46e3589fae598d1720f53598d1bab7
