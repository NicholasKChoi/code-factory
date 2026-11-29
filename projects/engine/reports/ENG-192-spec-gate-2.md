# ENG-192 spec-gate (round 2)

ticket-lint exited 0 with no output. Scope files exist: `scripts/mutation-items.sh`, `scripts/verdict.py` `rule_implementer`, the `agents/implementer.md` and `agents/review.md` mutation text, the `docs/guide.md` GATES row, and `tests/acceptance/test_mutation_items.py`. I found no `test_verdict.py` Mutation checks case, as the ticket says. Risk `standard` is right: none of the changed paths is in `criticalPaths`.

## Notes

- Criterion 2's "amending a test-file edit into the commit" is ambiguous. An amend that folds a working-tree edit into HEAD leaves the diff against the merge-base unchanged. The hash differs from the run before the edit but not from the run after it. The criterion should say which two runs it compares.
- `docs/guide.md` is the only doc found that says the script prints one line per item. `agents/review.md:101` and `agents/implementer.md:72` and `:147` are already in Scope.

## Spec gaps

- Scope (`agents/review.md`) and criterion 4 - The "stale record" test finding compares the hash over the whole range's test files, but `agents/acceptance-test.md` (lines 83-90) commits its own test files to the task branch after the implementer's report. A later review (the case `agents/review.md:94-98` describes) would then always see a different hash from the one the implementer quoted. It would raise a blocking "stale record" on every ticket that went through acceptance-test, and it would skip the row check. An implementer would have to guess how to handle this. Proposed fix: say what the review does about hash coverage when an earlier acceptance-test report exists. Either exclude the test files named in that report from the comparison, which needs the script to take an exclusion list or the hash to be per file, or compare against the acceptance-test's recorded tip instead. State the rule and add a test or scenario for it.
- Scope (`scripts/verdict.py`) and Scope (`agents/implementer.md`) - The rule is keyed on the `## Mutation checks` section and on the failing-line cell being the last cell. `agents/implementer.md:147-155` describes the record only as a bullet "Mutation checks: a table...". It sets no heading and no column order, and it lists the "alternative you substituted" after the failing line. A table that follows today's prose can end in the alternative column, which `verdict.py` would then misread. Real reports use the `## Mutation checks` heading, for example `reports/ENG-185-implementer-5.md`. Proposed fix: have the `agents/implementer.md` edit require the `## Mutation checks` heading and a column order that ends with the failing-line cell. Put the alternative before it, or in the break cell. [mechanical]
- Acceptance criteria 3 and 4 - Criterion 3 does not say how `verdict.py` handles a `## Mutation checks` section with no table, such as the "none run (rename only)" form in `reports/ENG-184-implementer-7.md`, or a section that holds a table plus prose. Scope says reports without a table are unaffected, but no criterion tests it. Proposed fix: add a criterion that a `needs_review` report whose Mutation checks section has no table still exits 0. Also add a case where the cell is `none.` or `gap: reason`, if "text is `none` or `gap`" means whole-cell equality. A row with `n/a` is then the only allowed non-location text. [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 3 owner=0 mechanical=2
