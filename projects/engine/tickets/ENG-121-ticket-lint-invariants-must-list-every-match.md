# ENG-121: ticket-lint requires the Invariants field to list every entry whose Paths match Scope

- **Type**: Chore
- **Component**: scripts
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Merging stays gated (`scripts/**` matches `scripts/ticket-lint.py`; the lint is read-only and opens no PR); Rules agree across agents and Plugin paths stay portable (`agents/**` matches `agents/ticket.md`, whose description of the lint must match the script); State upgrades are never skipped (`templates/**` matches `templates/ticket.md`, read to confirm no statement goes untrue; no edit expected, and the change touches no REPO.md field, state file format, or state dir layout, so no migration); No owner answer is lost (`bot/**` matches `bot/tests/test_ticket_lint.py`, run to confirm it still passes; no edit expected, and the change touches no bot code)
- **Unverified assumptions**: none
- **LOC estimate**: 30 (a loop change in `scripts/ticket-lint.py`, header text, one sentence in `agents/ticket.md`, one CHANGELOG bullet)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #175; discovery standalone 2026-11-21 report 12

## Context

`scripts/ticket-lint.py` `lint` checks Scope paths against INVARIANTS.md `Paths:` globs only when the `Invariants` field is exactly `none`, so a ticket that lists one invariant passes while omitting a second entry whose globs also match Scope. Spec-gate check 4 catches the omission later, and four re-specs (ENG-087, ENG-088, ENG-116, ENG-117) each cost a full round to add one. The lint should catch it before the gate.

## Scope

Pre-existing tests keep their assertions, except where Scope below names a changed rule.

1. `scripts/ticket-lint.py`, the `Invariants` block in `lint` (uses `read_invariants`, `scope_paths`, `find_invariants`): run the check for any `Invariants` value, not only `none`. For each entry with a `Paths:` line that matches at least one Scope path (same Scope text, backticked-path extraction, and `file:symbol` handling as today), the field must name the entry: its title appears in the field value as a substring, compared case-insensitively. Substring matching is intended: a field that names an entry with a short reason in the same value passes, and a title that is a prefix of another entry's title is satisfied by the longer one (no such pair exists in INVARIANTS.md today; tightening that is out of scope). An entry the field does not name is an error under the existing `invariants` rule. Report every missing entry, not only the first, so one lint run lists all omissions; each message names the entry and one Scope path that matched it. The `none` case keeps its error and now also lists all matching entries. A field that names an entry with no matching Scope path is not an error. Templates stay exempt. The same lookup rules for `--invariants` and the state-dir file, and the skip when no file exists, stay.
2. `scripts/ticket-lint.py` module docstring: the `Invariants: none` sentence in the usage header describes the old narrower check; state the new rule.
3. `agents/ticket.md` Lint section: the sentence listing what the lint checks says `Invariants: none` against INVARIANTS.md; make it match the new rule. Also check `agents/spec-gate.md` check 4 and `templates/ticket.md` for statements the change makes untrue (expected: none).
4. `tests/acceptance/test_ticket_lint_invariants.py`: add cases for the new rule (see criteria). Existing tests of the old rule that list an entry stay valid; any test that lists a non-matching name or relies on a listed value never being checked gets its setup updated. `tests/acceptance/test_ticket_lint_spec.py` and `bot/tests/test_ticket_lint.py` build tickets from the shared template; confirm they still pass without edits (their Scope names no guarded path).
5. `CHANGELOG.md` `## Unreleased`: one entry. State that the check also fires on a non-`none` field and that older tickets are not edited.

**Out of scope:** editing existing tickets to satisfy the new rule; changing how entries are matched to paths (`glob_regex`) or which Scope text is scanned; fuzzy or alias matching of names; the spec-gate checklist itself.

## Diagrams

Single script change, outside any control loop; no diagram required.

## Acceptance criteria

- [ ] A ticket whose `Invariants` field names one entry while Scope names a path matching a second entry's `Paths:` exits 1 with an `invariants` error naming the missing entry; adding that entry's title to the field makes it exit 0. A test fails if the check still runs only for `none`.
- [ ] When Scope matches two entries and the field names neither (including `none`), one run reports both, so a test fails if only the first is reported.
- [ ] Name matching ignores case; a test lists an entry in a different case and expects exit 0.
- [ ] (respec 1) When Scope matches two entries and the field names one of them in a different case, one run reports only the other entry; a test fails if the case-differing entry is reported as missing or if the unnamed entry is not reported.
- [ ] (respec 1) This ticket file, linted with the changed script against the state dir's INVARIANTS.md, reports no `invariants` error.
- [ ] A listed entry whose globs match no Scope path, an entry with no `Paths:` line, a matching path only after `**Out of scope:**`, and a missing INVARIANTS.md file all still exit 0 (the existing non-match cases keep passing under a non-`none` field too).
- [ ] The error line number is the `Invariants` field's line.
- [ ] `templates/ticket.md` still lints clean.
- [ ] Pre-existing tests keep their assertions except where Scope item 4 names a setup change; `commands.acceptance` and `commands.lint` pass.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-21

- Underspecified: the `Invariants` field omitted "State upgrades are never skipped" (`templates/**` via `templates/ticket.md`) and "No owner answer is lost" (`bot/**` via `bot/tests/test_ticket_lint.py`), so the ticket failed the rule it adds; the Invariants field was written without re-running the Paths match over every Scope path.
- Changed: both entries listed with their read-only reason; Scope item 1 states substring matching is intended; added criteria for a mixed case (one entry named in another case, one missing) and for this ticket linting clean under the new rule.
- No branch work exists yet; nothing to keep or discard.

## Rework 1 - 2026-11-21 (review)

Review (reports/ENG-121-review-6.md) passed tip 91ecab45de1185947008d9eb2b622529bb28326c except for one finding; the production change is correct.

Findings:
- `tests/acceptance/test_ticket_lint_invariants.py:104-132`: the three new tests repeat one two-entry Scope setup and differ only in the `Invariants` value and the expected missing entries.

Required fixes:
- [x] Fold the three tests into one `subTest` table (a `MISSING_CASES` constant beside `GLOB_CASES`) with rows `(scope, inv, missing titles)`, the six rows and per-row assertions listed in the review report. Every recorded mutation must still fail at least one row; re-run the mutation checks.
