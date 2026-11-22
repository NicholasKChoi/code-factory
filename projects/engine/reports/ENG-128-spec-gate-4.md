# ENG-128 spec-gate report (4)

Read at origin/main (after `git fetch`). ticket-lint.py: no errors or warnings. No scratch checkout made.
Gaps 1, 2, 3 and 5 from report 2 are closed (probe, Risk high, migration test, handoff timing, usage range).

## Verdict: NEEDS_SPEC

## Gaps

1. Item 16 (untested hotspot, Risk high) - Scope 5 / criterion 9. The manager's handling of exit 4 (no `issue:`,
   command under Needs you, filed once as a handoff, never re-filed) and of a skipped start (no `issue:`, no
   Needs you line) is prompt text in `commands/manage.md`. Criterion 9 is met only by a reviewer reading that
   text, and no test fails if the manager logs an `issue:` on exit 4 again (the very bug this ticket fixes).
   Fix: move the decision into what the script prints and test that. `normal-shell:` already exists as the
   script-to-manager convention (`checkout.sh`, `migrate-state.sh`; `manage.md` Handoffs already files a
   `normal-shell:` command). Have the exit 4 message carry a line `normal-shell: <command>` naming
   `systemctl --user restart code-factory-bot.service`, add that to criterion 1 (the test asserts the line and
   that the command follows it), and word the manage.md Bot step as "a `normal-shell:` line goes under Needs you
   and is not an `issue:`". That drops the new Handoffs kind (the existing `normal-shell:` kind covers it) and
   leaves only the exit-4 / skipped-start mapping as text. If the owner prefers a new kind, the criterion needs
   a test-backed form of the same decision.

2. Scope 1 / header (contract) - `forget` ends in `start` (the function) when boards remain, so after this change
   `forget <board>` can also exit 4 (unit present, manager unreachable), where today it exits 1 or starts an
   own copy. Scope says `service()` is unchanged for `forget` and lists `forget` as out of scope, but its
   exit-code contract changes. Fix: say that `forget` inherits exit 4 through `start`, and list that in the
   header comment (Scope 3) and the `docs/guide.md` sentence; or have `forget` keep today's behavior.
   Without it an implementer guesses whether `forget` stays untouched.

## Notes (non-blocking)

- `start` registers the board in `bot-boards` before `start()` runs; on exit 4 the board stays registered. State
  that it stays (the owner's restart then picks it up), so a test or implementer does not guess.
- The `*)` arm's `sed -n '2,14p'` already prints line 14 (`set -euo pipefail`), a non-comment line. Deriving the
  range from the header (stop at the first non-comment line) fixes both; Scope 3 allows it.
- Scope 6 says README lists no PROJECT.md fields; README line 77 does mention `questionBoard` and
  `driveOnAnswer`. It is not made untrue, so no edit is needed, only a more accurate sentence.
- Quoted names check against the base: `service()`, `install_service`'s `show-environment` probe, `unit_file`,
  `INVOCATION_ID`, the exit 1 and message at `start`, `migrations/008-rescan-issues.sh` header, the
  `maxOpenQuestions` block in `templates/PROJECT.md`, `stateVersion: 9` with latest migration 009, and
  `test_task_clones_migration.py` asserting `stateVersion == max(migration numbers)`. No existing test pins the
  old exit 1 or its message; `test_question_bot_stale.py` has no unit file, so its cases are unaffected.
- `docs/guide.md` lines 345 and 369-371 are the two statements Scope 6 names; both exist as described.
