# ENG-254 review 8

- Ticket: ENG-254 (Feature, risk standard), delta review after Rework 1
- Branch: eng-254-rework-py-append, tip eb1327be7a03c33d477d34c80efd0c7f208bb4e2, base origin/main
- Delta: `78bb6cee54f1807b104aac5a408cdb98516ee16c..eb1327be` (the tip review 6 bounced). It touches `scripts/rework.py` (header comment only) and `tests/acceptance/test_rework.py` (`test_unparsed_report` only).

## Blocking findings

None.

## Required fixes from review 6

1. `tests/acceptance/test_rework.py:267`: landed. `test_unparsed_report` is now a table of (name, path, reason), with `"no ## Verdict heading"` for the no-verdict-block row and `"cannot read report"` for the missing-file row. Each reason goes through `assert_refused` (`:270`), which checks it with `assertIn` at `:141`. Both strings are verdict.py's own reasons (`scripts/verdict.py:264`, `:333`), and `scripts/rework.py:238` passes them on as `{report}: unparsed: {e}`. If `:238` drops `{e}`, both rows fail. Implementer report 7 records that break failing both rows at `:270` via `:141`, and the claim row "reason on stderr" now points at that assertion.
2. `scripts/rework.py:13`: (text) landed verbatim, rewrapped only. It keeps every fact the review listed. I checked the stated order against `append` and `_checked_report` (`:234-243`): parse, then the word check, then the `text-only` agreement. The order matches.

The delta touches nothing else.

## Acceptance criteria

The ticket has no criteria tagged `(rework N)` or `(respec N)`. Review 6's verdicts stand, and the one gap it found is now closed:

1-6, 8-11: pass (review 6, unchanged by the delta).
7. Unparsed exits 2, non-bounce word exits 3, no fixes exits 3: pass. The test now checks verdict.py's reason (see above).

## Invariants touched

The delta changes one comment and one test, and no invariant path behaves differently. Review 6's results stand: merging stays gated; the rules agree across agents; plugin paths stay portable; state upgrades are not touched.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section is skipped.

## Non-blocking notes

Review 6's notes still apply: manage.md exit-2 prose, step-1 ordering, the "no criteria list" message, and the fence handling in ticket-lint.py.

## Coverage

- Read the full delta diff, the `assert_refused` helper, `_checked_report`, and verdict.py's Unparsed sites.
- Test files across the branch: the only test change since review 6's full read is `test_unparsed_report`. No test was deleted or weakened.
- `mutation-items.sh check` over origin/main with implementer reports 5 and 7: exit 0, nothing printed, hash current. No acceptance-test report exists, so no `--skip-hash`.
- Lint: `commands.lint` passed (allow_coverage 19 OK, load_budget 4 OK, migration-check clean).
- No UI in the diff, so no inspection. No acceptance tests run (review runs none).

## Verdict
verdict: APPROVE
tip: eb1327be7a03c33d477d34c80efd0c7f208bb4e2
