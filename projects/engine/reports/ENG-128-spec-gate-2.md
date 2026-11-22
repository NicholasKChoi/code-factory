# ENG-128 spec-gate report (2)

Read at origin/main. ticket-lint.py: clean (no errors or warnings). No scratch checkout made.

## Verdict: NEEDS_SPEC

## Gaps

1. Scope 1 / Criteria 1-3 (grounded behavior) - "systemd user manager cannot be reached" is never defined as a probe. Today's `service()` uses `systemctl --user is-enabled -q`, which fails the same way for "unreachable" and for "reachable but disabled". Scope says a reachable-but-disabled service keeps today's behavior, so the two must be told apart. An implementer must guess the probe, and the test stub must answer by subcommand. Fix: name the rule: unreachable means `systemctl` missing or `systemctl --user show-environment` fails (the probe `install_service` already uses). Add a criterion for the reachable-but-disabled case (unit file present, probe succeeds, `is-enabled` fails, bot not running): `start` still starts its own copy. Criterion 3 covers only enabled and no-unit-file.

2. Risk - `standard` is understated. `question-bot.sh start` exit codes are a contract that `manage.md`, `drive.md`, and `file.md` depend on, and this ticket changes it (exit 1 becomes 4). The ticket itself says the Rules-agree invariant applies and the order of checks matters (the running check must stay first). That hits strongModelTriggers (changes an existing cross-component contract current callers depend on; order of operations). Fix: set Risk `high`. Item 16 below then applies.

3. Untested hotspots (consequence of gap 2).
   - The migration rewrites every user's `projects/*/PROJECT.md`, and a revert does not undo it on users' state. Criterion 6 says "idempotent" but Scope 6 specifies no migration test. Fix: add a criterion naming an acceptance test (sibling of the 009 migration case, on `fixture.py`) with rows: field inserted right after the `maxOpenQuestions` block; fallback after `driveOnAnswer` and after `questionBoard` when `maxOpenQuestions` is missing; an existing `questionBot` line untouched; a second run changes nothing; no other line changed.
   - The ordering (running-and-matching check before the unreachable check) has a test (criterion 2), and the manual skip has tests. Both are fine.

4. Scope 4 (manage.md Bot) - timing of the handoff is contradictory. The Bot step runs at the start of the mode. Handoffs says a handoff is filed at Final summary step 4 from the Needs you list (only a few cases file at once). "File one `kind=handoff` item on exit 4" does not say when, so the implementer may file at start or at the end. Fix: say the Bot step records the command under Needs you, and Handoffs (add "an unreachable-service `question-bot.sh` restart command" to its kind list) files it at step 4 in a drive pass with `questionBoard` true. Or say explicitly "file at once, at the Bot step", with the skip-if-open rule.

5. Docs / Scope 1 - the `*)` usage arm prints `sed -n '2,14p' "$0"`. Adding the new exit-code and option lines to the header comment pushes the usage past line 14, so the printed usage would be cut off. Add to Scope: keep that range covering the whole header, and add a test or criterion that `question-bot.sh` with no argument prints the new option and exit code.

## Notes (non-blocking)

- Scope 2 leaves the option name to the implementer and the board-versus-option argument order open. `allow.sh` has `question-bot.sh start *`, so any order matches, but fix the shape (for example `start --respect-manual <board>`) so the `manage.md` call and allow coverage agree.
- Scope 5: `docs/guide.md` line about "Every mode but `status` then starts the bot itself" also becomes conditional on `questionBot`. The README does not list PROJECT.md fields (grep found no `maxOpenQuestions` or `questionBot` there), so no README edit is needed.
- Existing tests: no test pins the old exit 1 or the "cannot reach" message (grepped tests/ and bot/tests). `test_allow_coverage` pins only `start x`, which still passes.
- Typed Chore though it adds a field and changes an exit code; the ticket already admits this. Consider Feature.
- Quoted names check out against the code: `code-factory-bot.service`, `INVOCATION_ID`, `$unit_file`, `migrations/009-max-open-questions.md` shape, and the `maxOpenQuestions` block in templates/PROJECT.md. The `PROJECT.md` field parser in `bot/board.py` (`maxOpenQuestions`) is a pattern to follow for `questionBot`.
