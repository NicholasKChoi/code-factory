# ENG-229 implementer 7 (rework 1)

- Ticket ENG-229, branch `eng-229-lint-structure-claim-warning`, tip `fd496d897c46e3589fae598d1720f53598d1bab7`, checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-229-lint-structure-claim-warning`.
- No own-commit check needed: the checkout had no `origin/<branch>` ref; tip before the call equals the reviewed tip 394f399.

## Files touched

- `tests/acceptance/test_ticket_lint_spec.py`: deleted the non-match row `the outputs of `f` and `g` agree on a table of inputs` (no realistic break fails it); wrapped the over-long row list of `test_structure_claim_warns_once_per_criterion_for_each_family`.
- Ticket Required-fixes box ticked.

## Tests

`python3 -m unittest discover -s tests/acceptance -p "test_ticket*.py"`: 64 ran, OK. `py_compile` of scripts and tests: ok. No production code changed, no pre-existing assertion edited.

## Mutation checks

`mutation-items.sh` at `at fd496d897c46e3589fae598d1720f53598d1bab7 1e640d424a743750`. Only the non-match test's rows changed text/line; the other items moved lines only (the wrap), and their breaks from the prior record stand unchanged.

Ran in scratch `mutate-ENG-229`, provisioned with nothing (stdlib only). `tree-record.sh` of the task checkout before and after: status listing empty both times, hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times (match). Single-test command: `python3 -m unittest discover -s tests/acceptance -p test_ticket_lint_spec.py -k ignores_observable` (passes unbroken).

| Item | Break | Failing assertion |
|------|-------|-------------------|
| test_ts:187 test name claim "observable behavior" (claim row; row `a module loads while a forbidden import throws`, :188) | `scripts/ticket-lint.py:91` `\bimports\s+no\b` widened to `\bimports?\b` | test_ticket_lint_spec.py:193 |
| test_ts:187 claim "data sharing" (row `the two tickets share the same file`, :191) | `scripts/ticket-lint.py:89` widened to `\bshares?\s+the\s+(\w+\s+){0,2}\w+` | :193 |
| row `a sibling ticket that shares a file with the linted ticket` (:189) | `scripts/ticket-lint.py:89` widened to `\bshares\s+(\w+\s+){0,2}\w+\s+(with\|of)\b` (code-noun discriminator dropped) | :193 |
| row `it shares a file with the linted ticket` (:190) | same break as the row above | :193 |
| row `the outputs of f and g agree...` | no realistic break fails it | deleted |

The positive-test items (:169, :181, :183-185, :195-201) are unchanged in content from the reviewed record (lines shifted by the wrap only).

## Verdict-side notes

Codegen/build: not set. Lint: py_compile ok; full `commands.lint` and `commands.acceptance` not rerun beyond the ticket tests (no production change since review's clean lint run). Doc claims: none added. Unverified assumptions: none added. Out-of-scope findings: none. Invariants: unchanged.

## Verdict
verdict: needs_review
tip: fd496d897c46e3589fae598d1720f53598d1bab7
