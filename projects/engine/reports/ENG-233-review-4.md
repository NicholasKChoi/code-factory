# ENG-233 review 4

Branch eng-233-manage-load-budget, tip 276008720d524ebf80e2225052295dcbf6f3f9b4, base main (ENG-238 present: MANAGE_LIMIT = 180000 with headroom comment). Docs ticket, full review.

## Blocking findings
None.

## Acceptance criteria
- Subsection names the test file, `MANAGE_LIMIT`, `budget_failure`, `commands/manage.md`; states bytes and exact-at-limit passes: PASS. `budget_failure` reads "rb", `len(f.read())`, `size <= limit` returns None.
- Headroom, stay at or under without editing, only split or trim ticket changes it: PASS. Matches the MANAGE_LIMIT comment in the test file.
- How to trim (redundancy only, no unique rule/exception/pointer) and design change instead of raising: PASS.
- No byte count quoted: PASS (the guide text holds no figure).
- Only `docs/guide.md` changes: PASS (`git diff --name-only origin/main...HEAD`). `MANAGE_LIMIT` unchanged; manage.md is 175132 bytes, at or under 180000.
- No INVARIANTS regressions: PASS.

## Doc claims checked against code
- Test name `test_manage_md_is_within_its_limit` calls `budget_failure(path, MANAGE_LIMIT)` on `commands/manage.md`: true.
- Failure message names the file, size, and limit: true (f-string in `budget_failure`).
- "Over it, the test fails": true.
- `wc -c` reads bytes: true.

## Invariants
Rules agree across agents: holds (no rule added). Merging stays gated: untouched. Plugin paths stay portable: repo-relative prose only, no absolute path.

## Bot reconciliation
No `reviewBot` run applicable (docs only; none raised).

## Non-blocking notes
None.

## Coverage
Reviewed docs/guide.md diff, tests/acceptance/test_load_budget.py, the ticket, and the implementer report. No tests changed, so no mutation items. Lint, UI inspection, and the acceptance suite were not run (docs only; commands.lint does not cover prose).

## Verdict
verdict: APPROVE
tip: 276008720d524ebf80e2225052295dcbf6f3f9b4
