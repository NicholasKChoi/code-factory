# ENG-229 review 6

Branch `eng-229-lint-structure-claim-warning`, tip `394f399060e48a85789002a31e70b79a36e32307`, base `origin/main` (662b422). Full review (first review of this ticket). Scratch `review-eng-229-lint-structure-claim-warning`.

## Blocking findings

- tests/acceptance/test_ticket_lint_spec.py:185 - test - The test name `test_structure_claim_ignores_observable_behavior_and_data_sharing` makes two claims: observable behavior is ignored, and data sharing is ignored. The implementer's Mutation checks have a claim row only for the data-sharing claim (the row-3 widening, failing at :192). The "observable behavior" claim has no claim row. The report also says that "no break of the current table fails" the observable-behavior rows (`the outputs of ... agree on a table of inputs`, `a module loads while a forbidden import throws`) or `the two tickets share the same file`. Under common.md Tests, a row that no recorded break fails is unproven or dead. Criterion 3 names exactly this behavior, so it counts. - Fix: add a claim row for "observable behavior" with a break that fails :192, and a break for each remaining non-match row, or delete a row no realistic break can fail. I probed the regex table at the tip (`STRUCTURE_CLAIMS` loaded directly). Two realistic over-broad breaks exist:
  (a) `scripts/ticket-lint.py:91` (row 5): widen it to `\bimports?\b`, so any mention of an import counts. Precondition: at the tip, `a module loads while a forbidden import throws` gets no `structure-claim` warning (0 hits). After the break it gets 1, and :192 fails on that row. The positive rows still pass.
  (b) `scripts/ticket-lint.py:89` (row 3): drop the code-noun and `with|of` discriminator, giving `\bshares?\s+the\s+(\w+\s+){0,2}\w+`. Before: 0 hits on `the two tickets share the same file`. After: 1 hit, and :192 fails on that row.
  No realistic break I tried hits `the outputs of `f` and `g` agree on a table of inputs`. Record a break that fails it, or delete that row.

## Acceptance criteria

1. pass. The table test row `a test fails if the folding is not shared with `normalizeName`` (:170) asserts one warning at its line and exit 0. The implementer's Bug record shows :182 failing at base 662b422 with `0 != 1` on that row.
2. pass. The probe confirms each of the 7 regex rows has at least one test phrasing that matches only that row: row 0 `the helper is shared with`, row 1 `the folding is not shared`, row 2 `shares the same helper with`, row 3 `imports no`, row 4 `does not import`..., row 5 `never imports`, row 6 `through a private helper`. Removing any row therefore fails :182, and the record's per-row drops confirm it.
3. pass on behavior: the probe shows 0 hits on all five non-match rows, and :192 has a recorded break for the `shares a file with` rows. The test's mutation coverage of the observable-behavior half is the blocking finding above.
4. pass. :200 (no `--spec`) has a recorded break, and `test_clean_ticket_passes` (:88) is unchanged.
5. pass. :196 and :197 pin the two advice halves, not the full sentence, and both have recorded breaks.
6. pass (review-checked). The docstring entry (ticket-lint.py:44-48) lists the trigger phrasings and the `shares a file with` exclusion, all true of `STRUCTURE_CLAIMS`. The agents/ticket.md:126-127 bullet carries the rule.
7. pass for pre-existing assertions (the diff only adds lines to the test file) and for `commands.lint` (run, clean, details under Coverage). For `commands.acceptance`: I did not run it (review runs no acceptance tests). The implementer reports `test_ticket*.py` passing (64).
8. pass. See invariants.

## Invariants

- Rules agree across agents: holds. The added sentence in agents/ticket.md agrees with spec-gate.md Check 2 (a criterion one only a reviewer can meet is a gap, and a claim is rewritten as what a test sees). A grep of agents/, commands/, pipelines/, references/ finds no other statement of the rule and no list of lint rules.
- Merging stays gated: holds. No gh pr calls are added.
- Plugin paths stay portable: holds. No paths are added to prompts.
- spec-checklist: Contracts, Scope, Naming, and the Engine invariants items for agents/** and scripts/** hold. No REPO.md or state format changes, so no migration is needed.

## Mutation record check

- `mutation-items.sh` over origin/main..tip prints `at 394f399060e48a85789002a31e70b79a36e32307 d7bcef986b5ba4de`. The implementer's report quotes the same final hash, so the record is not stale. No acceptance-test report exists.
- Items :169, :179, :181, :182, :183, :185, :191, :192, :194, :196, :197, :199, :200 all have rows whose failing line is the item's own.
- Claims of `test_structure_claim_warns_once_per_criterion_for_each_family`: "once per criterion" (per-regex reporting, the rejected alternative), "each family" (per-row drops), plus case-insensitivity. All have rows.
- Gap: the "observable behavior" claim of :185 (blocking finding above).

## Bug record

The regression test failed at base 662b422 on the :182 count assertion, not on setup, and the advice test also failed there. The fix lands at the cause the ticket's Context names (`spec_checks`, Acceptance criteria loop).

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## UI inspection

Not run: `commands.preview` is empty, and the diff has no browser UI.

## Non-blocking notes

- tests/acceptance/test_ticket_lint_spec.py:178 is 149 characters. Every other line in the file and in ticket-lint.py is 120 or under, and the sibling `test_review_only_criteria_warn_per_phrasing` (:151) wraps its tuple. It is worth wrapping while editing the test for the finding above.
- Rows 0, 1, 3 and 4, as the ticket's table specifies them, also match data criteria. Probe hits:
  - `the session data is not shared between users`: rows 0 and 1
  - `the cache is shared between workers`: row 0
  - `the CSV loader imports no rows when the file is empty`: row 3
  - `the importer does not import duplicate rows`: row 4

  This is per spec and only a warning, but the docstring's "asserts how code is organized" describes intent more narrowly than the match does. It may be worth a follow-up if these false positives show up in tickets.
- `shares the helper with f` (no adjective between `the` and the noun) matches row 2 as intended, and `unshared` does not match row 0 or 1. Both are fine.

## Coverage

- Reviewed: `scripts/ticket-lint.py` (docstring, `STRUCTURE_CLAIMS`, the `spec_checks` criteria loop), `agents/ticket.md` (the Write bullet), `tests/acceptance/test_ticket_lint_spec.py` (the four new tests, plus the `lint` and `criterion_line` helpers).
- Compared against the sibling tests :151-167 and the exemplar `tests/acceptance/test_lock.py` (table cases with subTest).
- `commands.lint` ran clean: `bash -n`, `py_compile`, shellcheck (present), `test_allow_coverage.py` (19 ok), `migration-check.sh` exit 0.
- REPO.md Review checklist: the Every diff, Engine prompts and Scripts sections were applied. No REPO.md field changed, no new prompt step needs an input, and the script has no destructive step.
- Not run: `commands.acceptance` (review runs no acceptance tests).

## Required fixes

- [ ] tests/acceptance/test_ticket_lint_spec.py:185 - Give the name claim "ignores observable behavior" a recorded claim row, and give every non-match row at :186-190 a recorded break that fails :192, or delete the row. Breaks that work:
  - row 5 at `scripts/ticket-lint.py:91` widened to `\bimports?\b`: `a module loads while a forbidden import throws` goes from 0 to 1 warning;
  - row 3 at `scripts/ticket-lint.py:89` widened to `\bshares?\s+the\s+(\w+\s+){0,2}\w+`: `the two tickets share the same file` goes from 0 to 1.

  For `the outputs of `f` and `g` agree on a table of inputs`, record a break that fails it, or delete the row. Re-run `mutation-items.sh` and quote the new `at` hash.

## Verdict
verdict: REQUEST_CHANGES
tip: 394f399060e48a85789002a31e70b79a36e32307
text-only: no
