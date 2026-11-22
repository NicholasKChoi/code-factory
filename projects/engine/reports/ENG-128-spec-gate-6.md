# ENG-128 spec-gate report (6)

Read at origin/main after `git fetch`. ticket-lint.py: no errors, no warnings. No scratch checkout made (file reads were enough).

## Verdict: READY

Both gaps from report 4 are closed:
- The exit 4 message carries a tested `normal-shell:` line. manage.md maps that line to Needs you, and Handoffs already files a `normal-shell:` command, so no new kind is needed. Criteria 1 and 2 test the script side.
- `forget` with boards remaining is now in Scope 1, in the header (Scope 3), in the guide (Scope 6) and in criterion 2. The board stays registered on exit 4. The usage output must be exactly the header comment.

## Checks (all pass)

1. Grounded: `start`, `service()`, `install_service`'s `show-environment` probe, `unit_file`, `INVOCATION_ID`, the `case` arms, `sed -n '2,14p'` (it does print the `set -euo pipefail` line), `migrations/008-rescan-issues.sh` shape, the `maxOpenQuestions` block in `templates/PROJECT.md`, `stateVersion: 9` with latest migration 009, and `docs/guide.md` lines 345 and 369-371 all match the base.
2. Testable: the criteria state observable outcomes. No existing test pins the old exit 1 or its message. `test_question_bot_stale.py` has no unit file, so its cases are unaffected. `test_allow_coverage.py` is covered by the existing `start *` rule. `stateVersion` is checked as the maximum migration number by `test_task_clones_migration.py` line 645.
3. Open questions: none.
4. Invariants: all five Paths-matching entries are listed and none is contradicted.
5. Contracts: the `normal-shell:` convention matches `checkout.sh` and `migrate-state.sh`.
6. Dependencies and size: none, about 115 lines.
7. Diagram: present.
8. Decisions: PROJECT.md Decisions is empty, so nothing conflicts.
9. On merge: `none`.
10. Risk: `high` is correct (it changes an exit-code contract and an order of operations).
11. Docs: the guide and manage.md are in Scope. `drive.md` and `file.md` need no edit. `control.py` and `test_control.py` only quote the `start` command, so they are unaffected.
12. Input validation: the only input is one `questionBot` front matter field, so no schema library applies.
13. Correct as written: the quoted behavior matches the code.
14. No throwaway work: no open ticket in TASK-GRAPH overlaps (ENG-123, 129 and 130 are unrelated).
15. Unverified assumptions: the systemctl behaviors are listed and the tests use a `PATH` stub.
16. Hotspots (high risk), each with a failing test:
    - The running-before-reachability order is covered by criterion 5.
    - The stale-signature fall-through is covered by criterion 1.
    - The `forget` path is covered by criterion 2.
    - Reading the field from the board's directory is covered by criterion 6.
    - Migration insertion and idempotency are covered by criterion 8.
    - The manager's exit 4 handling is prompt text, but its decision is carried by the `normal-shell:` line the script prints, which is tested.
17. Rule exceptions: `--respect-manual` is an option, not a prose exception. The "every mode but status starts the bot" statements are in `manage.md` and `docs/guide.md`, and both are edited.

## Notes (non-blocking)

- Scope does not say whether the exit 4 message goes to stdout or stderr. `checkout.sh` and `migrate-state.sh` print `normal-shell:` on stdout, and today's exit 1 message goes to stderr. The criteria say "output", so a test should check both streams combined.
- `bot/board.py` reads `maxOpenQuestions` with a whole-file regex, not only the front matter. The implementer reading `questionBot` the same way is fine.
- `drive.md` and `file.md` still start the bot on a manual project. This is explicitly out of scope.
