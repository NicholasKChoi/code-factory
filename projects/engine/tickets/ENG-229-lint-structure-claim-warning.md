# ENG-229: Warn on a criterion that asserts how code is organized

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: none
- **LOC estimate**: 35 (one pattern table and `rep` call in `spec_checks`, the header entry in `scripts/ticket-lint.py`, one bullet extension in `agents/ticket.md`; tests excluded)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #309; discovery report `discovery/standalone-2026-12-09-1.md` item 2

## Context

`ticket-lint.py --spec` is meant to catch, on the writer's side, criteria that spec-gate will bounce; it warns `review-only` only when a criterion says a reviewer reads the code. Two criteria in another repo's tickets (a helper "is shared with" another function; a component "imports no server-only module") passed lint and bounced at spec-gate, because they state how code is organized and no test input can tell the two structures apart. Cause: `spec_checks` in `scripts/ticket-lint.py`, in its Acceptance criteria loop, has no rule for such phrasings, so nothing warns; the acceptance tests in `tests/acceptance/test_ticket_lint_spec.py` pin only the existing rules, so the gap was never exercised. The same defect appears nowhere else: `agents/ticket.md` states the "behavior, not today's code" rule but names no structure phrasing.

Docs: `scripts/ticket-lint.py` module docstring (the only list of lint rules; `docs/guide.md` names the script but no rule)

## Scope

- `scripts/ticket-lint.py`, `spec_checks`, in the Acceptance criteria loop next to `review-only`: add warning rule `structure-claim`, reported per criterion line (one warning per line however many phrasings match), only under `--spec` like its neighbours. Matching is case-insensitive over the criterion line, from a table of patterns, one row per family:
  - shared with/between: `is|are` (optionally `not`) `shared` followed by `with` or `between` ("is shared with", "is not shared with", "are shared between"); also "not shared".
  - shares the X: `shares the` followed by up to two words and then a code noun (`helper`, `function`, `logic`, `code`, `implementation`, `module`, `routine`), then `with` or `of`. Discriminator: the family matches only when the thing shared is code. "shares the same helper with `f`" matches; "shares a file with the linted ticket" (data, article `a`, noun `file`) is the named non-match, and no row may match it.
  - imports no: `imports no` ("imports no server-only module").
  - does not import: `does not import`, `doesn't import`, `do not import`, `don't import`.
  - never imports: `never imports`.
  - through a helper: `through a private helper`, `through a shared helper`.
  The table is the source for the test in criterion 2; the implementer may widen a row's wording variants but not make any row match the non-match above. The message says the criterion states how code is organized, which no test input can tell apart, to keep the structure in Scope, and to state what a test observes (outputs that agree on a table of inputs; a module that loads with a forbidden import made to throw).
- `scripts/ticket-lint.py` module docstring: add a `structure-claim` entry beside `review-only` (rule, trigger, that it is a warning needing `--spec`). That docstring is the only doc of the rules; the user guide and spec-gate name `ticket-lint.py` but no rule list, so neither is untrue after the change.
- `agents/ticket.md`, Write, the "Criteria describe behavior, not today's code" bullet: extend it so a criterion never asserts how code is organized (a helper is shared, a module imports or avoids another); that goes in Scope, and the criterion states what a test observes because of it. `agents/spec-gate.md` already rejects such criteria, so it needs no edit.
- `tests/acceptance/test_ticket_lint_spec.py`: add cases in the style of `test_review_only_criteria_warn_per_phrasing` and its neighbours. Existing tests keep their assertions; the search found none that pins the full set of warning rules or a criterion the new rule matches.
- Existing open tickets under `tickets/` are not edited. `ENG-194` ("a sibling that shares a file with the linted ticket") is the real false-positive that a broader `shares ...` regex would hit; the table above excludes it.

**Out of scope:** checking Scope lines (the rule reads criteria only); detecting every structure assertion; changing `review-only`, the exit code, or any other rule; edits to `agents/spec-gate.md`.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] With `--spec`, a criterion saying a helper or logic is shared with/not shared with another function (for example "a test fails if the folding is not shared with `normalizeName`") produces one `structure-claim` warning at that criterion's line; exit code stays 0. The base prints no such warning.
- [ ] With `--spec`, a criterion in each family of Scope's table (shared with, not shared, shares the X with, imports no, does not import, never imports, through a helper) produces one `structure-claim` warning at its line, covered by a table test with at least one phrasing per row (for example "The component imports no server-only module; the type check and lint pass"). A test fails if any row is removed from the rule.
- [ ] A criterion that describes observable behavior (outputs of two functions agree on a table of inputs; a module loads while a forbidden import throws) produces no `structure-claim` warning, and neither does a criterion where "shares a file with" describes data (a sibling ticket that shares a file with the linted ticket). A test fails if the `shares the X` row matches that last phrasing.
- [ ] Without `--spec`, `structure-claim` never prints, and a clean ticket still prints nothing. A test fails if the rule runs without `--spec`.
- [ ] The warning text states that the criterion describes how code is organized and tells the writer to keep the structure in Scope and state what a test observes; a test pins the stated advice, not the full sentence.
- [ ] The `scripts/ticket-lint.py` docstring lists `structure-claim` with its trigger, and `agents/ticket.md` carries the added rule in the "Criteria describe behavior" bullet (review-checked: text no test can run).
- [ ] Pre-existing tests keep their assertions; `commands.lint` and `commands.acceptance` pass.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-12-15

- Underspecified: Type was Chore though the change adds a lint warning (owner answer: standalone Bug, the missing warning is a lint defect), and the phrasing boundary was left to the implementer.
- Changed: retyped as Bug with cause and `Docs:` line in Context; Scope now lists the pattern table and the `shares the X` discriminator (code noun; `shares a file with` is the named non-match); criteria 2 and 3 name table rows and the test that must fail.
- Standing: no branch work exists.

## Rework 1 - 2026-12-15 (review)

Source: reports/ENG-229-review-6.md; passed tips: none; bounced tip: 394f399060e48a85789002a31e70b79a36e32307

### Findings

- tests/acceptance/test_ticket_lint_spec.py:185: the test name claims it ignores "observable behavior" and "data sharing"; the mutation record has a claim row only for "data sharing", and the non-match rows at :186-190 lack recorded breaks.

### Required fixes

- [x] tests/acceptance/test_ticket_lint_spec.py:185 - Give the name claim "ignores observable behavior" a recorded claim row, and give every non-match row at :186-190 a recorded break that fails :192, or delete the row. Breaks that work:
  - row 5 at `scripts/ticket-lint.py:91` widened to `\bimports?\b`: `a module loads while a forbidden import throws` goes from 0 to 1 warning;
  - row 3 at `scripts/ticket-lint.py:89` widened to `\bshares?\s+the\s+(\w+\s+){0,2}\w+`: `the two tickets share the same file` goes from 0 to 1.

  For `the outputs of `f` and `g` agree on a table of inputs`, record a break that fails it, or delete the row. Re-run `mutation-items.sh` and quote the new `at` hash.
