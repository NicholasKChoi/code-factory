# ENG-149 review (10)

Branch `eng-149-question-bot-only-one-board`, tip `b06a4333c0180437bde4369d2822f9c751a55363`, base `origin/main`. This is a full review after Rework 1. Review-8 bounced the tip `a73ca01`, and the only change since then is `tests/acceptance/test_question_bot_only.py`. `origin/main` is 7 commits ahead of the branch, and `git merge-tree` merges it cleanly. Q156 (A) settled the Type, so it is not raised here.

**Verdict: REQUEST CHANGES.** There is one blocking finding, and it is text only. Every Required fix from Rework 1 landed, and every test assertion has a failing break in the implementer records. The code is correct against the contract. The problem is prose this diff adds. It says that ending an `--only` run with `stop` gets the skipped board served, or its drive request served, but `stop` starts nothing. Two other added guide sentences claim more than the code does.

Review-8 filed these sentences as non-blocking notes. The Bar makes an added doc or message sentence that the code contradicts always blocking. The drive-request case also has a material impact: an owner who runs `stop` as the prompt says gets no drive until something starts a bot.

## Blocking findings

1. **(text)** contract. The added prose says that a `stop` ending the `--only` run gets the skipped board served. That is false: `stop` (scripts/question-bot.sh:56-67, case at :300-302) starts nothing. The board, or its drive request, is served only by the next start without `--only`, and control.py's drive request has no bot to read it until then. The rule is stated in several places, and each one is corrected below in the same pass so the statements agree (Rules agree across agents). Apply each replacement verbatim.
   - scripts/question-bot.sh:294.
     Current: `echo "skipped: the bot serves only $serving (start --only), so $b is served once a plain question-bot.sh start or stop ends the --only run"`
     Replacement: `echo "skipped: the bot serves only $serving (start --only); a plain question-bot.sh start or stop ends the --only run, and $b is served from the next start without --only"`
     Facts kept: the `skipped:` prefix; the served board `$serving`; `(start --only)`; `$b` named; a plain start or stop ends the `--only` run (ticket Scope); `$b` is served afterwards.
   - commands/drive.md:44-45.
     Current: `or is served once the owner ends the \`--only\` run with a plain \`start\` or \`stop\`; it is success.`
     Replacement: `or is served from the next start without \`--only\` once the owner ends the \`--only\` run with a plain \`start\` or \`stop\`; it is success.`
     Facts kept: the request waits for the owner's bot (unchanged text before it); the owner ends the run with a plain `start` or `stop`; it is success.
   - commands/file.md:49-50.
     Current: `or is served once the owner ends the \`--only\` run with a plain \`start\` or \`stop\`; it is success.`
     Replacement: `or is served from the next start without \`--only\` once the owner ends the \`--only\` run with a plain \`start\` or \`stop\`; it is success.`
     Facts kept: the same as in drive.md.
   - commands/manage.md:557-558.
     Current: `(the board's items post once the owner ends the \`--only\` run with a plain \`start\` or \`stop\`)`
     Replacement: `(the board's items post from the next start without \`--only\` once the owner ends the \`--only\` run with a plain \`start\` or \`stop\`)`
     Facts kept: the board's items post; the owner ends the run with a plain `start` or `stop`.
   - docs/guide.md:414.
     Current: `the request waits for the bot you run, or is served once you end the \`--only\` run.`
     Replacement: `the request waits for the bot you run, or is served from the next start without \`--only\` once you end the \`--only\` run.`
     Facts kept: the request waits for the bot you run, or is served after the `--only` run ends.
   - docs/guide.md:363. The `status` mode runs no start (manage.md:550, "every mode but `status`").
     Current: `` `start --respect-manual <board>`, which every manager mode, `drive`, and `file` run, leaves it ``
     Replacement: `` `start --respect-manual <board>`, which every manager mode but `status`, `drive`, and `file` run, leaves it ``
     Facts kept: drive and file run it; it leaves the `--only` bot alone.
   - docs/guide.md:367. After the bot dies, a `start --only C` serves only C (question-bot.sh:95-96).
     Current: `bot dying (a reboot, a kill), after which the next start serves every registered board.`
     Replacement: `bot dying (a reboot, a kill), after which the next start without \`--only\` serves every registered board.`
     Facts kept: the bot dying ends the run (a reboot, a kill); the next start serves every registered board.
   - Why it matters: the drive.md and file.md wording tells the owner that `stop` gets their drive request served. After a `stop`, nothing reads the request until a later `drive`, `file`, manager pass, or plain start. The script message and manage.md state the same rule and must agree with them.

## Spec gaps (NEEDS_SPEC)

None. Ticket Scope line 30 uses the same loose parenthetical ("its drive request is served, once the owner ends the `--only` run"). The replacements above keep everything the ticket requires: the line says a plain start or stop ends the run, and the prompts treat the line as success with no `issue:`. They change no behavior, so no spec decision is needed.

## Rework 1 Required fixes

All of them landed (`git diff a73ca01..HEAD`):
- :59 is kept. The registry break and the launch-registry break are recorded against it (implementer-9).
- :72 and :81 (old :82) are kept. The launch-registry break fails both while the pid checks pass (implementer-9).
- The old :77 pid assertion is deleted, and the subTest is renamed "the same --only board reports running".
- The old :85 is now `self.assertEqual(self.only(self.board).returncode, 0)`, and the persist break fails :85 (old :86) (implementer-9).
- The old :117, :210, and :247-248 are deleted.
- The old :201 (now :199) is kept, and the add-registry break is recorded against it (implementer-9).

## Acceptance criteria

| # | Criterion | Verdict | Evidence |
|---|-----------|---------|----------|
| 1 | `--only` serves only the named board | pass | question-bot.sh:95-96 and :288. Test :51 and :59. The `if false` and launch-registry breaks fail them. |
| 2 | The registry stays byte-identical, including a vanished entry; preconditions come before the action | pass | `boards_list` skips the prune and rewrite (95-104), and the `--only` branch does not append (288-289). Preconditions at :46-47. The prune break fails :52, and the add break fails :60 and :199. |
| 3 | Four cases (replace / same board / different board / plain start), each failing under its own break | pass | :71 (`if false`), :72 (launch-registry), :76 (skip the early return, the rejected alternative), :80 (sig records only the flag), :81 (launch-registry), :85 (persist). The pid-kept part of the same-board case has no assertion; review-8 offered deletion. The code meets it: only the early return at 149-152 prints `running` in `start()`, and that path does not restart. |
| 4 | Deferral: `skipped:` names A, pid kept, no systemctl, B registered; A reports running | pass | 290-297. Test :104-115 and :117-123. Each assertion has a recorded break (implementer-7): deferral disabled, served board missing from the line, registration moved behind the deferral, skip-then-restart, no record written, deferral calls `service`, same-board branch broken. |
| 5 | The deferral is bounded (plain start, stop, dying, plain start with a matching sig) | pass | Clearing points at :66, :150, :165, :175 via `stop`, :210, and `only_run`'s `running` check at :86. Every row of :149-167, plus :125-130, :132-147, and :169-176, has a recorded break (implementer-7, stop row under the combined break). |
| 6 | A manual `--respect-manual --only` project skips, also with the unit installed; a non-manual project starts; either order; the rejected-ordering break | pass | The manual check (284-287) runs before `start()`'s refusal (145). Test :180-188, :190-199, and :239-243. The rejected-ordering break fails :243. "Leaves the registry untouched" on the manual path holds by code (exit at 286, before 288) but no test asserts it (see notes). |
| 7 | Usage error without a board; a missing board fails; paired rows fail on their own `usage:` break | pass | 273-283. Rows 2 and 3 fail on :207 under the two fixed-order parse breaks, and row 1 fails on :206. Missing board: :213 and :214 have breaks. |
| 8 | Unit installed: exit 1, names `uninstall-service`, no systemctl, bot and registry unchanged, each with a break | pass | 145-148 runs before the early return, the probe, and `stop`. `assert_refused` :224-228 each has a break (refusal removed, message, after probe, after stop, prune). |
| 9 | Plain `start` and `forget` unchanged; existing tests keep their assertions | pass | With `only_board` empty and no record, the paths are unchanged apart from `rm -f` of `bot.only`. No pre-existing test file is in the diff. I ran no tests. Implementer-9 ran only the new file; implementer-7 recorded the `test_question_bot*` run. |
| 10 | Usage equals the header; header and guide describe `--only`, the end rule, and the deferral; no "always every board"; prompts describe `skipped:` | pass, with the text finding | Header lines 2-13. The guide at 346-367, 385-386, and 412-414. manage.md 555-558, drive.md 42-46, file.md 47-51. The usage awk at :319 is unchanged. Finding 1 corrects wording in these passages; what each covers is complete. |
| 11 | `commands.lint` passes | pass | Ran it in the scratch: exit 0. shellcheck is present. |
| 12 | No INVARIANTS.md regressions | pass | See below. |

Checked unit (full review: every test in `test_question_bot_only.py`; no acceptance-test report exists). Every outcome assertion has a failing break in implementer-3, -7, or -9, and the code and test lines involved have not changed since those breaks were recorded. The exception, `test_question_bot_only.py` changing after implementer-7, touched no assertion still in place.

These assertions have no named break: the `returncode == 0` checks on act steps, the preconditions (:46-47, :65, :101, :144, :162, :172, :211), and the setup `started` checks. They guard the setup and are what common.md asks for. Review-8 itself dictated the returncode form at :84.

## Invariants touched

- **Merging stays gated** (`scripts/**`, `commands/manage.md`): holds. The diff adds no `gh` call.
- **Rules agree across agents**: holds for the rule's structure. The only readers of `start --respect-manual` output are manage.md:551-558, drive.md:40-50, and file.md:45-54, and each treats the `--only` `skipped:` line as success. Finding 1 aligns the follow-up wording, and the replacements state it the same way in all of them. control.py's exit-4 hint (`start <board>`, a plain start) ends an `--only` run, which is consistent. allow.sh:62 on `origin/main` still covers `question-bot.sh start *`.
- **Plugin paths stay portable**: holds.
- **No owner answer is lost** (adjacent): holds, as the owner accepted. Boards left unserved during an `--only` run catch up when they are next served. `bot.alive` lists only the served boards, so control.py sends drive and file to the exit-4 path.
- **State upgrades**: not touched. `bot.only` is a runtime file, and a missing file means no run.

## Doc claims checked

- Implementer-9 lists no new doc claims; its only prose change is a subTest name, which `assertIn("running")` checks.
- Header lines 2-13, the CHANGELOG entry, and the guide hunks at 343-367 and 382-386: true apart from finding 1.
- manage.md, drive.md, and file.md additions: true apart from finding 1.

## Bot reconciliation

Skipped: REPO.md has no `reviewBot` block.

## Non-blocking notes

- test_question_bot_only.py:34: the helper `only(*args)` is `script("start", ...)`, and many calls pass no `--only`. A name like `start_with` would state its intent (also in review-8).
- test_question_bot_only.py:167: the expected list `sorted([board, other]) + [third]` depends on "third" sorting after the other two board paths. `sorted([self.board, self.other, third])` would state the intent.
- Criterion 6's "leaves the registry untouched" on the manual `--only` path has no assertion. It holds by code, and the earlier `RespectManual.test_manual_skips_from_the_boards_directory` guards the same ordering.
- question-bot.sh:145 and :156: with a hand-installed enabled unit, an own-copy `--only` bot, and a plain start, the start takes `systemctl restart`, clears the record, and the own copy keeps running. This already happened before the change for any own-copy bot; `install-service` stops the bot first (also in review-8).
- `start()` takes no lock, so a `start --only` racing a manager's `start --respect-manual` can interleave the pid, sig, and record writes. This already applied to the pid and sig files before the change.

## Coverage

- Reviewed in full: scripts/question-bot.sh, tests/acceptance/test_question_bot_only.py, and every hunk in CHANGELOG.md, docs/guide.md, commands/manage.md, commands/drive.md, and commands/file.md.
- Compared against: test_question_bot_service.py (ServiceCase helpers, the `assert_mismatched_bot_left_running` helper style, RespectManual, Usage), test_question_bot_stale.py (BotCase), scripts/control.py (`waiting`), and allow.sh on `origin/main`.
- Records read: the Mutation checks in implementer-3, -7, and -9; review-8; and the ticket including Rework 1.
- Ran `commands.lint`. I ran no tests and no mutations.
- No UI inspection: `commands.preview` is empty and the diff has no browser UI.
- REPO.md Review checklist: I applied Every diff (no REPO.md field change, no migration needed, CHANGELOG entry present, rule agreement covered by finding 1), Engine prompts (the `skipped:` line comes from the script and is read by the three prompts; nothing in a headless pass needs a dialog), and Scripts (the usage header matches the parsing and exit codes; the only new destructive step is `rm -f` of the runtime record, decided by the `flock` check `running` and `-s`). Bot and Hook do not apply.
- Scratch `review-eng-149-question-bot-only-one-board` removed after writing this report (see the handback for the result).
