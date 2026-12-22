# ENG-305 spec-gate report (4)

Ticket: tickets/ENG-305-port-question-bot.md (Feature, M7, risk high, includes Re-spec 1). I read `origin/main`: `scripts/question-bot.sh` (header, `start`, `stop`, `bot_pid`, wrapper), `scripts/plugin.py` (`script_cmd` exists), `scripts/allow.py` (the `question-bot start *` rule), `hooks/register.ts`, and `git grep question-bot.sh` outside `migrations/`. Lint gave only `sibling-overlap` warnings on hub files and the new-file hits for `question-bot.py`, which item 3 of Scope declares new.

## Previous gaps (spec-gate-2) are closed

- The inside-the-unit, `forget`, and running-and-matching rewrite cases each have a criterion (respec 1, a/b/c).
- Scope 4 now fixes the order: the settings check, the boards check, and the `--only` refusal come before the rewrite and none rewrites. Its criterion matches `start` in the `.sh` (lines 165-180: `boards_list`, `--only` refusal, then the running check, then the unit block).
- Two criteria pin the lock surviving the `run` exec and the bot child outliving a killed wrapper.

## Checks

- **Grounded scope (1):** every named file exists. The `git grep` finds exactly the sites Scope lists (`bot/run.py` 2, `commands/drive.md`, `commands/file.md`, `commands/upgrade.md`, `docs/guide.md`, `references/manage/questions.md`, `scripts/control.py`, `test_allow_coverage.py`, `test_control.py`, the five `test_question_bot_*` files). None is left out.
- **Criteria (2):** all observable by test. The model's transition list is a coverage rule over an implementer-chosen state space, not a pinned count. The `.sh` header equality is review-checked, but the usage-output comparison on both impls in the model's bad-arguments transition also catches drift.
- **Tests that depend (2):** `test_allow_coverage.py`, `test_control.py` (lines 216, 279, 285, 344, 446) and the five `test_question_bot_*` files are all named with a rule for them.
- **Open questions, decisions, contracts (3, 5, 8):** none open; unit rows match the M7 design.
- **Invariants (4), On merge (9), risk (10), docs (11), validation (12), no throwaway (14):** fine. Risk `high` is right (lock, group kill, unit file).
- **Hotspots (16):** each has a failing test: group `TERM` stop (criterion with marker), lock inheritance across `exec` and to the bot child, rewrite order (three exits before, running check after), signature compatibility (mixed-impl test), no second bot, unit rewrite idempotence.
- **Rule exceptions (17):** none added.
- **Correct as written (13):** the quoted quirks (`bot_pid` greps `bot/run.py` in `/proc/<pid>/cmdline`, `kill -- -pid` with pid fallback, 5 s wait, fd 7 held across `exec`, `sort -u`, signature inputs) match the `.sh`.

## Notes

- `test_question_bot_pid.py`'s `tr` shim stops meaning anything once no `tr` pipeline remains; the case keeps passing but may no longer fail for the reason it names. Not blocking.
- The model's lost-lock transition needs a hook both impls reach after `start`'s running check; the ticket suggests a stub `uv` or `python3 -m venv` in `ensure_venv`. The implementer should use one mechanism for the model and `LostLockCase`.
- The wrapper's `HUP` and `INT` exits are covered only if the model's transitions send them; `TERM` is covered by `stop`. Low risk.
- LOC estimate text says "seven subcommands"; fine.

## Verdict
verdict: READY
