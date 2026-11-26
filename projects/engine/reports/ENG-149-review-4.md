# ENG-149 review (4)

Branch `eng-149-question-bot-only-one-board`, tip `2df0e537fee42985d277ffaddbf0ccfd9ed6180d`, base `origin/main`. Full review (first review of this branch).

**Verdict: NEEDS_SPEC.** There are two spec gaps. The test findings below also block: the implementer fixes them in the same pass that follows the re-spec.

## Spec gaps (NEEDS_SPEC)

1. **Type is Chore, but the change adds behavior the owner sees.** Under review's Chore rule, a Chore changes nothing the owner sees. This ticket adds a new `start --only` option, a new exit-1 refusal, and new docs. It cannot be made without changing what the owner sees, so it is not a Chore. **Decide:** the manager, or the ticket agent at re-spec, retypes it to Feature. No owner question is needed. Retyping changes no scope. acceptance-test runs either way, because the diff adds an acceptance spec (manage.md, "Never skip it ... when the diff adds or edits an acceptance spec").

2. **An `--only` run lasts only until the next manager pass on any project, and the bot can trigger that pass itself.** The ticket's Context says the purpose is a bot for one project "for a while". Its Scope says "a plain `start` (every registered board) replaces the bot". But every manager mode except `status` runs a plain `question-bot.sh start --respect-manual $PROJECT_DIR/QUESTIONS.md` (commands/manage.md:551, also commands/drive.md:41 and commands/file.md:46).
   - In the code, that call leaves `only` empty, so `boards_list` serves the registry (scripts/question-bot.sh:85-94). The registry list gives a different `sig` (scripts/question-bot.sh:99), so `start` restarts the bot onto every registered board (scripts/question-bot.sh:139-175).
   - With `driveOnAnswer: true`, the first answer the `--only` bot receives starts `drive-loop.sh`. That pass's first manager step reverts the bot, even when the pass is for the `--only` board itself. Nothing in docs/guide.md tells the owner this.
   - The code matches the Scope line, but that line defeats the stated purpose. The spec must pick one:
     - (A) A manager auto-start (`--respect-manual`) leaves a running `--only` bot alone. This needs the `--only` state recorded somewhere `start` can read (for example a marker beside `bot.signature`), and a rule for when it clears (`stop`, a plain `start` without `--respect-manual`, `forget`).
     - (B) Keep today's behavior and state it in the guide and the header. For example: "every manager pass runs a plain `start`, so an `--only` run lasts until the next pass on any project, including one an answer starts".
   - **Who decides:** the owner, since it changes what the feature is for. Recommendation: A, since B makes `--only` close to useless with `driveOnAnswer: true`.

## Blocking findings (REQUEST CHANGES; fix in the next implementer pass)

- tests/acceptance/test_question_bot_only.py:48 - test - **`assertIn(self.gone, self.registered())` can never be the assertion that fails.** It runs after the byte-identical check on line 47, and any prune or rewrite that drops `gone` fails line 47 first. No break can fail line 48 on its own, and as a post-action check it does not establish the data the test depends on (that the registry holds an entry whose file is missing). Direction: move it before the action as a precondition. Before `done = self.only("--only", self.other)`, assert `self.assertIn(self.gone, self.registered())` and `self.assertFalse(os.path.exists(self.gone))`, then delete line 48.

- tests/acceptance/test_question_bot_only.py:58-77 (`test_replaces_a_running_bot_and_a_plain_start_goes_back_to_every_board`) - test - **Three of the four claimed cases have no break of their own in the mutation record.** The only break the record lists for this test is "sig ignores the board list". Under that break, line 65 (`assertNotEqual(only_pid, all_pid)`) fails first, so the later cases are uncovered. Direction: record a break in a `mutate-149` scratch that fails each case below on its own assertion. If none fails it, rewrite that assertion.
  - Lines 69-70 (a repeated `--only` with the same board keeps running): break `start` so it skips the early return when `only_board` is set (scripts/question-bot.sh:139, `if [[ -z $only_board ]] && running && ...`). Expected: pid changes, and "running" is missing from stdout.
  - Lines 73-74 (a different `--only` board replaces the bot): break the sig so it records only that `--only` was used, not which board (scripts/question-bot.sh:99, hash `"only"` in place of `"${list[@]}"` when `only_board` is set). Line 65 still passes. Line 73 fails with `only_pid` unchanged.
  - Lines 76-77 (a plain `start` goes back to every board): break `--only` so it persists its board for later starts. For example, write `$b` to `$state/bot-only` at scripts/question-bot.sh:274, and have `boards_list` read that file when `only_board` is empty. Expected: `served()` is `[self.board]`, not both boards.

- tests/acceptance/test_question_bot_only.py:139-145 (`test_a_manual_project_skips_before_the_refusal`) - test - **No break in the record is the rejected alternative this test's name states.** common.md, Tests requires one: when a test name states a choice, at least one mutation is the rejected alternative. Here that alternative is a refusal that runs before the manual check. spec-gate's note even suggested placing the refusal "right after option parsing". Direction: record a break that moves the unit-file refusal into the `start)` case right after the parse loop, before line 267 (before `manual_project`). Expected: the exit code goes from 0 to 1, and the `assertEqual(done.returncode, 0)` row fails.

- tests/acceptance/test_question_bot_only.py:116-128 (`assert_refused`) - test - **The record has a break for the exit code only.** "refusal removed: 3 refused-with-unit tests fail" fails at line 122. Each other assertion needs a break that fails it on its own, or it is deleted:
  - Line 123 (`uninstall-service` in stderr): drop `uninstall-service` from the message at scripts/question-bot.sh:136.
  - Line 124 (no `normal-shell:` in stdout): move the refusal after the reachability probe (after scripts/question-bot.sh:151). In the unreachable row this gives exit 4 and a `normal-shell:` line. In the other rows, line 125 fails instead, because the probe calls `show-environment`.
  - Line 125 (no `systemctl` calls): move the refusal after the `is-enabled` call (after scripts/question-bot.sh:152). The stub records `--user show-environment` and `--user is-enabled`.
  - Lines 126-127 (bot still running, pid and sig unchanged): move the refusal after `stop || exit 1` (scripts/question-bot.sh:163). Line 126 fails because the bot is stopped.
  - Line 128 (registry unchanged): `boards_list` rewrites the registry with `gone` pruned before the refusal. For example, run the registry `mapfile`/`printf` at lines 88-89 for `--only` too, while still setting `list=("$only_board")`.

- tests/acceptance/test_question_bot_only.py:100-105 (`test_without_a_board_path_is_a_usage_error`) - test - **Rows 2 and 3 have no break of their own.** The recorded break "usage check skips `--only`" fails row 1 (`--only` alone starts a plain bot). Rows 2 and 3 also carry `--respect-manual`, so they still hit the usage error under that break. Direction: record a break that fails rows 2 and 3 on the `usage:` assertion. Example: change the loop at scripts/question-bot.sh:259 to `if` so only one option is consumed. Then `--only --respect-manual` treats `--respect-manual` as the board path and fails `no such board` with no `usage:` line. If no realistic break fails a row, delete it.

## Acceptance criteria

| # | Criterion | Verdict | Evidence |
|---|-----------|---------|----------|
| 1 | `--only` serves only the named board | pass | scripts/question-bot.sh:85-86. Test line 46. The record's registry break fails it. |
| 2 | Registry byte-identical: no add, no prune, a vanished entry kept | pass | Lines 85-94 skip the rewrite. Line 274 never appends. Tests lines 47 and 56 have recorded breaks. Line 48 is a finding. |
| 3 | Replace, go back, repeated `--only` keeps the pid | pass (code); coverage incomplete | sig covers `list` (line 99). See the test finding for lines 69-77. |
| 4 | `--respect-manual` with `--only`, either order | pass | The manual check (line 270) runs before `only_board` is set (line 274). Parse loop at lines 259-262. Tests lines 81-98. |
| 5 | No board path gives `usage:`; a missing board fails | pass | Lines 263-266 and 269. Tests lines 100-112. |
| 6 | Unit installed: exit 1, names `uninstall-service`, no systemctl call, no change | pass | Lines 135-138 check only `-f $unit_file`, after `boards_list` (which skips the registry rewrite for `--only`) and before the early return, the probe, and `stop`. Tests lines 115-137. |
| 7 | Plain `start`/`forget` unchanged; existing tests keep their assertions and pass | pass | Without `--only`, `only_board` is empty and the original branch runs. No pre-existing test file is in the diff. The pass result is from implementer-3's record (38 `test_question_bot*` tests). I did not run it. |
| 8 | Usage equals the header; header and guide describe `--only` | pass | The usage output is still the awk print of the header (line 297). Header lines 4-9. guide.md lines 357-361 and 379-380. |
| 9 | `commands.lint` passes | pass | I ran it in the scratch: exit 0. shellcheck is present. |
| 10 | No INVARIANTS.md regressions | pass | See below. |

Chore check: no pre-existing test assertion changed (holds). Behavior the owner sees does change (spec gap 1).

## Invariants touched

- **Merging stays gated** (`scripts/**`): holds. There is no `gh` call in the diff.
- **No owner answer is lost** (adjacent; `bot/**` is untouched): holds. An `--only` run leaves other boards unserved, as `forget` or `stop` does today. Text replies are caught up on the next serve (`bot/sync.py:201`, `missed`). A button on an unserved board fails visibly in Discord. The restart onto a different board set is the existing restart path.
- Rules agree across agents: manage.md, drive.md, and file.md call `start` without `--only`, and nothing they say about it changes. `allow.sh:62` (`question-bot.sh start *`) covers the new form. No REPO.md field or state format changed, so no migration is needed.

## Doc claims checked

- CHANGELOG entry: every clause holds against the code: one board, registry untouched, plain `start` goes back, combines with `--respect-manual`, and exit 1 naming `uninstall-service` while the unit is installed. Spec gap 2 may need a clause added.
- guide.md:349: "without `--respect-manual`" is correct.
- guide.md:360-361: "replaces a running bot ... a later plain `start` goes back ... either order" is true.
- guide.md:379-380: "`start --only` exits 1 while the unit is installed ... run `uninstall-service` first" is true.
- Header lines 8-9 are true.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section is skipped.

## Non-blocking notes

- **Ticket Scope item not done.** Scope names the guide sentence that says one process serves every registered board, and that sentence was not edited. guide.md:351-352 still reads "One background process serves every registered board and restarts itself if it exits." The header's line 2 says the same. Both are qualified a few lines later, so this is low impact. Suggested text for both: "One background process serves every registered board (or, with `start --only`, one board) and restarts itself if it exits." It keeps both facts: one process, and it restarts itself.
- **Bare loops instead of `subTest`.** The table loops at test lines 84, 94, and 101 do not wrap rows in `with self.subTest(...)`. The sibling tests do (tests/acceptance/test_question_bot_service.py:189, test_question_bot_pid.py:41, test_lock.py:244), and without it a failing row is not named. Wrap each row.
- **A service restart after an `--only` run serves the registry.** After reboot, a service-managed `run` serves the registry, not the `--only` board. The implementer reported this as out of scope, and it fits the ticket: the service refuses `--only` anyway.

## Coverage

- Reviewed in full: scripts/question-bot.sh, tests/acceptance/test_question_bot_only.py, the docs/guide.md hunks, and CHANGELOG.md.
- Compared against tests/acceptance/test_question_bot_service.py, test_question_bot_stale.py (BotCase), and commands/manage.md, drive.md, and file.md (bot start callers).
- I ran `commands.lint` and no tests or mutations, per the gate's rules.
- There was no UI inspection: `commands.preview` is empty and the diff has no browser UI.
- The REPO.md Review checklist sections that apply (Every diff, Scripts) were applied. The Scripts destructive-step item does not apply: `--only` adds no destructive step, and it skips the registry rewrite.
