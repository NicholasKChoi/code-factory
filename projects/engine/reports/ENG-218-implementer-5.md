# ENG-218 implementer report 5 (Rework 1)

Ticket ENG-218, branch eng-218-start-checks-bot-lock, tip ca01889ce630ba85cc5525d587aaf81ce1ab57c9 (was 6ce89d1), checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-218-start-checks-bot-lock. The branch tip was unchanged by `checkout.sh task`, so no own-commit check applied.

## Files touched
- tests/acceptance/test_question_bot_stale.py: the `setsid` shim copies `bot.signature` to `holder.signature` after the holder's start. A new helper `lose_the_lock(*flags)` runs an uncontended `start` to capture the signature this start would write, then runs `stop`. It then runs the contested start. It asserts the holder's signature differs from the loser's, `bot.signature` equals the holder's, and `bot.only` is absent. `assert_lost_start_fails` holds the exit, message and live-pid assertions. The `--only` scenario is a second test, `test_only_start_that_lost_the_lock_leaves_no_only_record`.
- The Required-fixes box in the ticket is ticked. No production code changed.

## Tests
`python3 -m unittest discover -s tests/acceptance -p test_question_bot_stale.py`, run through run.sh: 6 tests, OK. This is the single-file command for this spec. `commands.acceptanceSetup` is empty. The Bug regression at base was established in the earlier passes and this pass changes no production code.
Lint pieces I ran: `bash -n` on scripts and migrations, `py_compile` on bot, scripts and tests/acceptance, and `command -v shellcheck` (present at /usr/bin/shellcheck, but I did not run shellcheck on the scripts). I did not run `commands.unit`. Codegen and build are not set for this repo.

## Mutation checks
`mutation-items.sh` output was `at ca01889ce630ba85cc5525d587aaf81ce1ab57c9 631319c731b54c00` at the final tip. It was the same hash, `at 6ce89d1... 631319c731b54c00`, when the table was built. The checks ran in scratch `mutate-ENG-218`. The scratch held the task checkout's test file, committed. I ran `bash -n` and the test file, with no dependency install needed. `tree-record.sh` of the task checkout was identical before and after: ` M tests/acceptance/test_question_bot_stale.py`, hash 981825cf4c5bd961cd593dee37d52070c2ee697b.

Break lines are in scripts/question-bot.sh at 6ce89d1. "Check" is the `[[ $(cat "$took") != held ]]` block, :216.

| item (test file) | break | failing assertion |
|---|---|---|
| :156 | `echo "$sig" > "$sigfile"` (:223) moved above the check | :156 `bot.signature == holder_signature` (both tests) |
| :157 | the `--only` record write (:224) moved above the check | :157 `assertIsNone(bot.only)` (only-test) |
| :155 | sig drops `${list[@]}`, so the loser's and holder's signatures are equal | :155 `assertNotEqual(holder_signature, own_signature)` |
| :144 | held check flipped to `== held`, so the uncontended start fails | :144 start returncode 0 |
| :161 | the loss path `exit 1` changed to `exit 0` | :161 `assertNotEqual(returncode, 0)` |
| :162 | the loss path also prints `started` to stdout | :162 `assertNotIn("started")` |
| :163 | the message changed to "lock lost" | :163 `assertIn("another bot took the bot lock")` |
| :164 | the loss path writes `"$wrapper"` to `$pidfile` | :164 recorded pid is the live holder |
| :168 and :177 | the same breaks reach these through `assert_lost_start_fails`, so each failure is attributed there (`--only` test: :161, :162, :163, :164, :157, :156) | the rows above |
| :172 | `stop` skips the kill when the registry has THIRD, so the later `start` exits "runs outside this session's view" | :172 returncode 0 |
| :173 | the success text changed to `launched` | :173 `assertIn("started")` |

Stated choice, the rejected alternative: "the loser must not write its records." The alternative implementation writes the signature or `--only` record before the check, which the :156 and :157 rows break.

## Doc claims
None added. The helper docstring says: "Runs `start` so its wrapper loses the lock to another bot; returns the start, the holder's pid and the signature this start would have written." This is true per `lose_the_lock`.

## Invariant check
Merging stays gated: no PR path is touched. The change is test-only.

## Unverified assumptions
No additions.

## Out-of-scope findings
None.

## Verdict
verdict: needs_review
tip: ca01889ce630ba85cc5525d587aaf81ce1ab57c9
