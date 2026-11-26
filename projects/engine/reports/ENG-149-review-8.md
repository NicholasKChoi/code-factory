# ENG-149 review (8)

Branch `eng-149-question-bot-only-one-board`, tip `a73ca01ba2d0987d926960c9d51391210e14e40c`, base `origin/main`. Full review after Re-spec 1.

**Verdict: NEEDS_SPEC.** One spec gap: the ticket is still `Type: Chore`. The code and docs match the re-spec and I found no correctness defect. The test findings below also block; the implementer fixes them in the pass that follows the type decision.

## Spec gaps (NEEDS_SPEC)

1. **Type is Chore, but the change adds behavior the owner sees.** This is review-4 gap 1, still open. Review's Chore rule says a Chore changes nothing the owner sees. This change adds `start --only`, a new exit-1 refusal, a new `skipped:` line, and new deferral behavior, so it cannot be a Chore. Ticket-5 explains why the ticket agent could not retype it cleanly: `templates/ticket.md` and `scripts/ticket-lint.py` reject a Feature with Milestone `none`, and `pipelines/standalone.md` takes only bugs and chores. It handed the choice to the manager, and nothing on record shows a choice was made (the ticket, TASK-GRAPH, and checkpoint are unchanged). **Decide (manager):** pick ticket-5's (a) a plugin fix that lets a standalone ticket carry an owner-requested addition, (b) move the ticket into a milestone, or (c) set `Type: Feature` by hand and accept the lint error. Retyping changes no scope and no code. If (a) relaxes review's Chore rule instead, this gap goes away.

## Blocking findings (test; fix in the next implementer pass)

- tests/acceptance/test_question_bot_only.py (several lines) - test - **Assertions with no failing break of their own in any implementer record.** Review checks the record per assertion, not per test. For each line below, either record a break in `mutate-149` that fails that assertion on its own, or delete the assertion. Breaks are suggested where a realistic one exists.
  - Line 59 (`served() == [extra]` in `test_an_unregistered_board_is_not_added`): the record's registry break (`boards_list` `if false`) names test 1 and the replace subTest, not this test. implementer-3's "4 tests fail" names no tests, and the code changed after it. Record the `if false` break against this line: served becomes `[board, other]`.
  - Line 72 (`served() == [other]`, subTest "--only replaces"): under the registry break, line 71 (pid) fails first. Break: compute `sig` from `only_board` but launch the bot with the registry list (scripts/question-bot.sh:185, pass the registry's lines in place of `"${list[@]}"`). The pid changes, so line 71 passes, and served is `[board, other]`, so line 72 fails. The same break fails line 82 (subTest "a different --only board").
  - Line 77 (pid kept, subTest "same --only board"): under the recorded "skip the early return" break, line 76 fails first. No realistic break prints `running` and still restarts the bot. Delete line 77, or record a break that fails it.
  - Line 86 (`served() == every`, subTest "plain start"): under the recorded "persist" break, line 85 (`started`) fails first, because the bot's sig matches. Replace line 85 with a returncode check (`self.assertEqual(self.only(self.board).returncode, 0)`), so that the persist break fails line 86. Under that break, served stays `[self.board]` and is not both boards. Line 86 is the case criterion 3 names.
  - Line 117 (`assertNotIn("skipped:")`, subTest "the served board reports running"): under the recorded "same-board branch broken" break, line 116 fails first. Delete it, or record a break of its own.
  - Line 201 (registry unchanged in `test_respect_manual_starts_a_non_manual_project_in_either_order`): no entry names this test. Record the "add board to registry on `--only`" break against it.
  - Line 210 (`assertFalse(bot_running())` in the usage rows): row 1 fails on line 208 (returncode 0) under "usage check skips `--only`". Rows 2 and 3 fail on line 209. No break exits 1 with a `usage:` line and still starts a bot. Delete it, or record a break.
  - Lines 247-248 (`skipped` and `stub_calls == []` in `test_a_manual_project_skips_before_the_refusal`): under the recorded rejected ordering, line 246 fails first. Line 247 is also asserted by `test_respect_manual_skips_a_manual_project_in_either_order`, which has its own breaks. Delete both, or record a break for each.
  - Why it matters: an assertion that a break never fails first is not shown to check anything (common.md, Tests; criterion 3's per-case rule). Review-4 held `assert_refused` to the same rule, and implementer-7 fixed that one.

## Acceptance criteria

| # | Criterion | Verdict | Evidence |
|---|-----------|---------|----------|
| 1 | `--only` serves only the named board | pass | scripts/question-bot.sh:95-96 and 288. Test line 51. The record's registry break fails it. |
| 2 | Registry byte-identical; a vanished entry kept; preconditions before the action | pass | `boards_list` skips the rewrite (95-104), and `--only` does not append (288-289). Test lines 46-47 are the preconditions. Line 52 has the prune break, and line 60 has the add break. |
| 3 | Replace / same board running / different board / plain start back, each with its own break | pass (code); test findings above | Each subTest's first discriminating assertion has a recorded break (lines 71, 76, 81, 85). The second assertions in each case are findings. |
| 4 | Deferral: `skipped:` names A, pid kept, no systemctl, B registered; A prints running | pass | 288-297. Tests lines 104-125. Every assertion except line 117 has a recorded break. |
| 5 | Deferral bounded (plain start, stop, dying; matching-sig plain start) | pass | `stop()` clears the record (66), the early return clears it (150), the launch path runs `stop` first (175), `only_run` ignores a dead bot (86), and `run_foreground` clears it (210). Tests lines 151-178 have recorded breaks. |
| 6 | Manual `--respect-manual --only` skips, even with the unit installed; non-manual starts; either order; rejected-ordering break | pass | The manual check (284) runs before `start()`'s refusal (145). Tests 182-201 and 242-246 have the rejected-ordering break recorded. The "registry untouched" part holds in code (`--only` never registers), but no test asserts it for the manual path. See notes. |
| 7 | Usage error without a board; missing board fails; paired rows have their own `usage:` break | pass | 273-283. Rows 2 and 3 fail on line 209 under the fixed-order parse breaks. Line 210 is a finding. |
| 8 | Unit installed: exit 1, names `uninstall-service`, no systemctl, bot and registry unchanged, each with a break | pass | 145-148 sits before the early return, the probe, and `stop`. `assert_refused` lines 227-231 each have a recorded break (refusal removed / message / after probe / after stop / prune). |
| 9 | Plain `start`/`forget` unchanged; existing tests keep their assertions | pass | With `only_board` empty and no record, the paths are unchanged: the added `rm -f` calls only touch `bot.only`. No pre-existing test file is in the diff. The 44 `test_question_bot*` passes come from implementer-7; I did not run them. |
| 10 | Usage equals the header; header and guide describe `--only`, the end rule, and the auto-start deferral; no "always every board"; prompts describe `skipped:` | pass | Header lines 2-13. The guide hunks at 346-367, 385-386, and 413-414. manage.md 555-558, drive.md 42-46, file.md 47-51. The usage awk (319) is unchanged. |
| 11 | `commands.lint` passes | pass | Ran in the scratch: exit 0, with shellcheck present (/usr/bin/shellcheck). |
| 12 | No INVARIANTS.md regressions | pass | See below. |

Chore check: no pre-existing test assertion changed (holds). Behavior the owner sees changes (spec gap 1).

## Invariants touched

- **Merging stays gated** (`scripts/**`, `commands/manage.md`): holds. The diff adds no `gh` call.
- **Rules agree across agents**: holds. The only readers of `start --respect-manual` output are manage.md:551-558, drive.md:40-50, and file.md:45-54, and each now covers the `--only` `skipped:` line as success. control.py's exit-4 hint (`start <board>`, a plain start) ends an `--only` run, which is consistent. allow.sh:62 covers the new form.
- **Plugin paths stay portable**: holds. The added prose names `question-bot.sh start --only` as a command form, not a path call.
- **No owner answer is lost** (adjacent): holds. Unserved boards during an `--only` run catch up on text replies at the next serve, and the owner asked for this. `bot.alive` lists only served boards (bot/run.py:127), so control.py's `served()` correctly sends drive/file to the exit-4 path, and the drive request waits as the prompts say.
- State upgrades: no REPO.md field or state format a migration covers. `bot.only` is a runtime file, and a missing one means no run, so no migration is needed (ticket Scope).

## Doc claims checked

- Header lines 2-13: true. The deferral is at 290-297. The run ends with plain start, forget, stop (66), and install-service (225 `stop`), or with the bot dying (86).
- CHANGELOG entry: every clause holds against the whole branch.
- guide.md 346-367, 385-386, 413-414: true, apart from the two loose phrasings in Notes.
- manage.md, drive.md, file.md additions: true.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section is skipped.

## Non-blocking notes

- tests/acceptance/test_question_bot_only.py:34 - the helper `only(*args)` is `script("start", ...)`, and most calls pass no `--only` (for example `self.only("--respect-manual", third)` and `self.only(self.board)`). A name like `start_with` would state its intent.
- test_question_bot_only.py:151-169 - the end-of-run rows never show that the deferral was in force before `end()`. Each row can fail under its recorded break, but a check before `end()` would make each row show the change: for example, assert `skipped:` from `--respect-manual self.board` before the end.
- Criterion 6 "leaves the registry untouched" for the manual `--only` path has no test assertion. Implementer-7 deleted it as having no break. It holds by code, and the pre-existing `RespectManual.test_manual_skips_from_the_boards_directory` guards the same ordering.
- The skipped line (question-bot.sh:294) and manage.md:557-558 say the board is served, or its items post, "once a plain start or stop ends the `--only` run". After `stop`, nothing serves it until the next start, which a manager pass makes. This is loose but not false in practice.
- guide.md 365-366: "after which the next start serves every registered board" holds for a plain or `--respect-manual` start, not for a `start --only C`. guide.md 361-362: "every manager mode" should be "every manager mode but `status`", as in line 345.
- Edge case outside the ticket's reach: with an own-copy `--only` bot running and a hand-installed, enabled unit, a plain start takes the `systemctl restart` path and clears the record (165). The own copy keeps running, because the unit's `run` cannot take the lock. `install-service` stops the bot first, so only a hand-made unit gets here. This existed before the change for any own-copy bot.

## Coverage

- Reviewed in full: scripts/question-bot.sh, tests/acceptance/test_question_bot_only.py, and every hunk in CHANGELOG.md, docs/guide.md, commands/manage.md, commands/drive.md, and commands/file.md.
- Compared against: test_question_bot_service.py (ServiceCase, `RespectManual`, the subTest table at 188), test_question_bot_stale.py (BotCase), scripts/control.py (`served`, `waiting`), and bot/run.py (`write_alive`, `request_loop`).
- Records read: implementer-3 and implementer-7 Mutation checks, review-4, ticket-5, and spec-gate-6.
- I ran `commands.lint` and no tests or mutations, per the gate's rules.
- There was no UI inspection: `commands.preview` is empty and the diff has no browser UI.
- REPO.md Review checklist: Every diff, Engine prompts, and Scripts were applied. The Scripts destructive-step item covers only `rm -f` of the runtime record, which is decided by `running` and `-s`; no user data is at risk.
