# ENG-129 spec gate 4

**Verdict**: NEEDS_SPEC

Lint: ran `ticket-lint.py` against origin/main. It printed nothing, so no errors or warnings. Read the base at origin/main; ENG-124 and ENG-125 are not integrated and were judged as stated.

## Gaps

1. Scope / criterion 3 (review's check) - which implementer report is "the implementer's record" is not stated. After a rework the implementer writes a newer report whose Mutation checks cover only what it re-ran. A full-branch review would then find a test from the first run with no entry in the latest report. A reviewer must guess whether to flag it (record lost) or to look in older reports. The ticket names the acceptance-test report path (`<id>-acceptance-test-<n>.md`) but not the implementer's. Proposed fix: say review reads every implementer report of the ticket (`$PROJECT_DIR/reports/<id>-implementer-<n>.md`), and an item counts as matched when any of them has a failing break for it. A break recorded before a later edit of that item's test or code does not match it. In delta mode, the newest report covers the delta's items. Mirror that wording in criterion 3.

## Checked and fine

- Grounded scope: the implementer's "For each test you write" paragraph and Report back item, acceptance-test's Run paragraph and Report back item, review's `Every pre-existing test the diff edits` (line 88), the "implementer-run spec by its run and mutation record" sentence (line 44), and the Bar item on "a mutation check that a different assertion caught" (line 175) all exist.
- The mutation grep matches the ticket's list: `common.md`, `spec-gate.md` and `ticket.md` need no change. Nothing in `docs/`, `commands/` or `pipelines/` states the record shape. The README has no mention.
- Review runs before acceptance-test: confirmed in manage.md (`reviewed` leads to acceptance-test). The acceptance-test Report back has a "Tests written, one line each" list, so "names as its own" is checkable.
- Tests: the existing bot and acceptance tests assert no prompt wording. No search criterion targets code.
- Risk `standard` is right: no criticalPaths entry or strongModelTrigger applies to prose in `agents/`. Invariant "Rules agree across agents" is named and the criteria uphold it.
- Open questions none. On merge `none`. Unverified assumptions `none` is right for prose-only work. Diagrams are not required.

## Notes

- Depends on lists only ENG-125. It also relies on ENG-124, which is reached through ENG-125's own dependency. That is acceptable.
- Criterion 1's "describes an 'unchecked' entry" is a wording search over prompt prose. That is allowed, but do not turn it into a test.
