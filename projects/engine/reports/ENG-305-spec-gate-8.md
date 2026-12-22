# ENG-305 spec-gate report (8)

Ticket: tickets/ENG-305-port-question-bot.md (Feature, M7, risk high, includes Re-spec 1 and 2). I read `origin/main` after a fetch: `scripts/question-bot.sh` in full, `scripts/plugin.py` (`script_cmd` exists), `scripts/allow.py` (`question-bot start *`), `hooks/register.ts`, `commands/upgrade.md`, `docs/guide.md`, and `git grep question-bot.sh` outside `migrations/`. Lint gave `sibling-overlap` warnings on hub files (README, upgrade.md, test_allow_coverage.py; edits are one-word swaps, no code is removed or rewritten by the siblings) and a LOC warning (410). The Scope's LOC text says why the ticket is one unit (one state machine, one contract), so the warning stands answered.

## Previous gaps (spec-gate-4 and the re-spec 2 triggers)

- Bare `start` as a model input, so the no-boards exit is reached by `start`: Scope 1 and criterion 2 cover it. The `.sh` order (settings, boards, then the rest) matches.
- Lost-lock `to` predicate pins the winner's `bot.pid` and `bot.signature`: covered, and it matches the `.sh`, which exits 1 before writing records.
- In-unit rewrite, resolved-path match, kept PATH, restore on a failed `daemon-reload`, and the 127/126 wrapper loop each have Scope text and their own failing-test criterion.

## Checks

- **Grounded scope (1):** `git grep` on `origin/main` finds exactly the sites Scope lists (`bot/run.py` 2, `drive.md`, `file.md`, `upgrade.md`, `guide.md`, `questions.md`, `control.py`, `test_allow_coverage.py`, `test_control.py`, the five `test_question_bot_*` files). `modelcheck.py` and `plugin.script_cmd` exist.
- **Criteria (2):** each is observable by a test, with a named mutation that fails it. The model's transition list is a coverage rule over an implementer-chosen state space. The docstring-equality and no-`.sh`-mention criteria are doc or comment wording, which a reviewer may confirm. No criterion pins a count or list that goes stale, and none quotes a function name.
- **Dependent tests (2):** all named, with a rule for each. No other test names `question-bot.sh`.
- **Open questions, decisions, contracts (3, 5, 8):** none open; the unit rows match the M7 design.
- **Invariants, On merge, risk, validation, throwaway work (4, 9, 10, 12, 14):** fine. `high` is right: lock, group kill, unit file.
- **Docs (11):** every stale site found is in Scope. `docs/guide.md` "Rerun the install after moving the plugin" stays true.
- **Correct as written (13):** the quoted quirks match the `.sh`: `bot_pid` greps `bot/run.py` in `/proc/<pid>/cmdline`, `kill -- -pid` with pid fallback, the 5 s wait, fd 7 held across `exec`, `sort -u`, the signature inputs, and the log wording.
- **Unverified assumptions (15):** listed, including `daemon-reload` from inside the unit and `flock(1)` against `fcntl.flock`.
- **Hotspots (16):** each has a failing-test criterion: group `TERM` stop, lock across `exec` and to the bot child, rewrite order (three exits before, running check after), PATH kept, restore on failed reload, resolved-path match, signature compatibility with the `.sh`, and no second bot.
- **Rule exceptions (17):** none added. The in-unit rewrite keeps the "a start inside the unit never restarts itself" rule.

## Notes

- `commands/upgrade.md`: only line 58 (the "denied call" cost line) names `question-bot.sh`. Lines 41-42 say bare `question-bot` and are already true, so Scope's "rule sentence and stop sentence" edits resolve to line 58 only. The implementer will find this by grep.
- "The `ExecStart` token" means the `question-bot.sh` token (the second word after `/bin/bash`), so the implementer must pick the token by basename and not take the first word.
- The wrapper's `HUP` and `INT` exits are covered only if the model sends them; low risk.
- `test_question_bot_pid.py`'s `tr` shim may stop failing for the reason it names once no `tr` pipeline remains; it still passes.

## Verdict
verdict: READY
