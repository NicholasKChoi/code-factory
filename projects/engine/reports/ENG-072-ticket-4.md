# ENG-072 ticket 4 (re-spec 3)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-072-needs-spec-routing-latest-reports.md

ENG-072, "Decide a needs_spec row's route from its latest reports, and keep pending gate gaps in an owner-answer re-spec" (Bug, scripts, Risk high, about 70 business LOC, one unit, Depends on ENG-073). This re-spec closes spec-gate 3's one gap (item 16, a criterion met only by a reviewer reading prose):
- Scope adds `tests/acceptance/test_manage_next_calls.py`, a text-presence test in the style of `test_allow_coverage.py`. It fails when `commands/manage.md` loses any of these, and checks each one only inside its own section (sections confirmed at origin/main):
  - the `next.sh "$PROJECT_DIR" gaps` call in `## Owner answers`
  - the `next.sh "$PROJECT_DIR" report` call in `### Files`, at the research path (`## Owner questions`), and in the simplify brief (`## Batch gate`)
  - the shared-counter fallback in the launch-prompt line
  - the rule that a failed `report` means no launch
  - the rule that a failed `gaps` means no re-spec
- The Context table's last row names this test.
- The LOC note mentions the test. Tests are excluded from the count, and the ticket is still one unit under ~400.
- Criterion 6 is replaced with two criteria, both tagged (respec 3):
  - The test passes. It fails when any one item is deleted, and the implementer records each of those deletion runs. It fails at the base.
  - A required-content criterion: fold the Gaps with the answer, keep uncovered `owner` gaps open, log an `issue:` and stop on a failed `gaps` or `report`, never pick `n` by hand, and the Re-spec route points to Owner answers.
- Criterion 7 now says "the comment above the needs_spec re-gate check" instead of naming `regate`. Tagged (respec 3).
- Appended the `## Re-spec 3 - 2026-11-16` section.

ticket-lint: clean.

Diagrams: unchanged (the cross-component flowchart and the needs_spec state diagram).

Open questions: none.

Overlap: none new. ENG-073's `next.sh *` allow rule still covers the calls, and the new test needs no allow.sh change.

No scratch checkout was used.
