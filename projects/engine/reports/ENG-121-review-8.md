# ENG-121 review 8 (delta)

Branch eng-121-ticket-lint-invariants-must-list-every-match, tip ba838571dc659b5e2f5a1187743d8e125a59c371, base origin/main.
Delta mode: `git diff 91ecab4..ba83857` (review 6 passed 91ecab4 except Rework 1's one finding).

**Verdict: APPROVE**

## Blocking findings

none

## Spec gaps

none

## Rework 1 required fix

- Fold the three tests into one `subTest` table (`MISSING_CASES` beside `GLOB_CASES`), six rows, per-row assertions: **landed**.
  `tests/acceptance/test_ticket_lint_invariants.py:77-86` holds exactly the six rows review 6 listed (shared `TWO` scope
  and `BOTH` set constants). `test_every_unnamed_matching_entry_is_reported` (:116-130) asserts per row: returncode
  `1 if missing else 0`; `": invariants:"` count `== len(missing)`; each missing title present as `'<title>'`, each
  other title absent; `` `s/x-state.sh` `` when State scripts is missing; `:8: invariants` when missing is non-empty.
  `test_listed_entry_without_matching_scope_passes` kept as allowed.
- The delta touches only this test file. No production, doc, or CHANGELOG change.

## Tests against the Bar (whole branch, test paths)

`git diff origin/main...HEAD -- tests/` only adds lines: no pre-existing assertion removed or weakened. Every row can fail:
- none / Everywhere rows: fail on a `break` after the first report (count 1 != 2); Everywhere also fails on the only-`none` mutation (0 != 2).
- "Guarded dir (reason)" row: fails on only-`none` and on dropping the name check.
- "gUARDED DIR" two-path row: fails on only-`none` and on a case-sensitive compare (2 != 1).
- "Guarded dir, State scripts" row and one-path "gUARDED DIR" row: fail on dropping the name check; the one-path row also fails on a case-sensitive compare (1 != 0).
- `:8:` check: fails on reporting line 1. `` `s/x-state.sh` `` check: fails on dropping the path from the message.
This matches the implementer's mutation record (reports/ENG-121-implementer-7.md). The message uses `{title!r}`, so
`'Guarded dir'` is the exact form in output, and no other part of the message contains a quoted title, so the
absence assertions are meaningful.

## Acceptance criteria

Delta mode: no criteria are tagged `(rework 1)`; the criteria passed in review 6 are unaffected by a test-only refactor.
The criteria review 6 passed on the three removed tests (non-`none` field, both reported, case-insensitive, mixed case,
`:8:` line) are now covered by the table rows above: **pass**.
- `commands.lint`: **pass** (ran at the tip: exit 0).
- `commands.acceptance` across the suite: **unverified** (review runs no acceptance tests; implementer ran
  `test_ticket_lint*.py`: 25 pass, down from 27 because three tests became one).

## Invariants touched

Test-only delta; review 6's findings stand (all hold).

## Linter

`commands.lint`: exit 0.

## Bot reconciliation

REPO.md has no `reviewBot` block; skipped.

## Conventions

Table plus `subTest` loop follows `test_glob_semantics` and `test_non_matches_leave_none_passing` in the same file.
Commit message carries no ticket id or factory pointer.

## Non-blocking notes

1. Review 6 note 1 (non-match cases under a non-`none` field covered by one direct test) still applies; optional.

## Coverage

Reviewed: delta diff (one file), whole-branch test diff, `scripts/ticket-lint.py:359-368` message format, delta commit
message. Ran `commands.lint`. Not run: acceptance tests (review role). UI inspection: not applicable (no browser UI,
`commands.preview` empty). No REVIEW.md at the repo root.
