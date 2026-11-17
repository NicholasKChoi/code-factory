# ENG-072 spec-gate 3

Verdict: NEEDS_SPEC

Read at origin/main (7172417, ENG-068 item 16 merged): scripts/next.sh, commands/manage.md (Files, Owner answers, research and simplify paths), references/common.md Reports, tests/acceptance/test_next.py, agents/spec-gate.md item 16, agents/tech-lead.md "Merge risk and review focus". ENG-073 is not merged; its branch allow.sh has `Bash(bash $scripts/next.sh *)`, which covers `report` and `gaps`.

## Gate 2 gaps

1. Exit code (missing PROJECT_DIR exits 1, not 2): closed. Context states exit 1 unchanged, exit 2 only for the new forms; criterion 5 and Out of scope agree. Matches base (`${1:?}`).
2. Dependency on ENG-073: closed. `Depends on: ENG-073`, the rule group is stated, and ENG-073's branch rule is `next.sh *`.
3. Caller behavior on `report` and `gaps` failure: closed. Stop and log an `issue:`, no hand-picked `n`, and no re-spec on a failed `gaps`.
4. Research and simplify-brief report paths: closed. Both are in Scope (base lines 367 and 1052 exist as named) and in criterion 6.

## Gaps

1. Acceptance criteria and Context table, item 16 (high risk) - the Owner-answers fold and the failed-call stops (`report`: do not launch and do not hand-pick `n`; `gaps`: no re-spec) are prose with no test. The table's last row says "prose only ... the implementer's report quotes base and changed prose", and criterion 6 is met by a reviewer comparing quoted prose. Item 16 now says: a criterion met only by a reviewer reading the change is a gap, and it allows no waiver. Gate 2 accepted this row as a recoverable loop. That was before item 16 merged, and it does not hold now: a forgotten fold is the exact defect this ticket fixes (eight gate reports on ENG-051). The `gaps` code is tested, but nothing fails if the manager prose stops calling it. An implementer cannot satisfy item 16 without guessing a test. Proposed fix, keeping the decision in tested code:
   - Add a test in `tests/acceptance/` (beside `test_allow_coverage.py`, same style) that reads `commands/manage.md` and fails when any of these is missing: the Owner answers "Affects one ticket" text calls `next.sh "$PROJECT_DIR" gaps`; the Files paragraph, the research path, and the simplify brief each call `next.sh "$PROJECT_DIR" report`; the Files verbatim fallback line states the shared-counter rule.
   - Replace the criterion-6 "report quotes base and changed prose" with that test.
   - Update the table's last row to name it.
   - Keep the wording of what the prose must say (fold Gaps, stop on a non-zero exit) as a required-content criterion, not a quoted sentence.

## Checked, fine

- Grounded scope: `last`, `regate`, the three existing cases, the `reports` helper, and the manage.md and common.md locations all exist and match the quoted text.
- Testable criteria: table-driven; no stale counts; order is set only by `n` in file names; the base header exit line is wrong as the ticket says.
- Open questions: none.
- Invariants: named and not contradicted.
- Contracts: no CONTEXT.md names added.
- Size: about 70 LOC.
- Diagrams: both present.
- Decisions: agree.
- On merge: `none`.
- Risk: `high`, matches (a gate-eligibility route).
- Docs: the grep of `last(`, `-ticket-`, `-spec-gate-`, "next free" matches the ticket's list. `tech-lead.md` `<k>` stays.
- Input validation: not applicable.
- No overlap with ENG-073 or ENG-074.
- Unverified assumptions `none` is right.

## Notes

- Criterion 7 names the `regate` comment, which is a code identifier in a criterion. Say "the comment above the needs_spec re-gate check" if you touch it.
- The new test needs no `allow.sh` change after ENG-073, since `next.sh *` covers the calls the prompts add.
