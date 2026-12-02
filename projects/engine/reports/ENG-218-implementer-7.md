# ENG-218 implementer report 7 (Rework 2)

Ticket ENG-218, branch eng-218-start-checks-bot-lock, tip b33d2dbf8f333695867978812b9c5b2384f55996 (was ca01889), checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-218-start-checks-bot-lock. `checkout.sh task` left the tip unchanged, so no own-commit check applied.

## Files touched
- tests/acceptance/test_question_bot_stale.py: `lose_the_lock` docstring replaced with the ticket's text; the uncontended start's wrapper is recorded (`self.wrappers.append(int(self.read_state("bot.pid")))`) right after its assertion and before the `stop`. Lines after :144 moved down by one.
- Ticket Rework 2 boxes ticked. No production code changed.

## Tests
`python3 -m unittest discover -s tests/acceptance -p test_question_bot_stale.py` via run.sh: 6 tests, OK. `commands.acceptanceSetup` is empty. Lint pieces run: `bash -n` on scripts and migrations, `py_compile` on tests/acceptance, `shellcheck -S warning scripts/*.sh`: ok. I did not run `commands.unit` (no production or bot change). Codegen and build are not set.

Pre-existing tests edited: none.

## Doc claims
Docstring of `lose_the_lock`: "Runs `start` so its wrapper loses the lock to another bot; returns the start and the holder's pid." True per its `return done, holder`.

## Mutation checks
`mutation-items.sh` line: `at b33d2dbf8f333695867978812b9c5b2384f55996 6bfce7e9045825c7` (same at the final tip). Breaks ran in scratch `mutate-ENG-218` (committed copy of the branch; no dependency install, none needed), reset with `git checkout -- .` and `git diff --exit-code` after each. `tree-record.sh` of the task checkout before and after: clean status listing (empty), hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f both times; they match.

Rows below marked "run now" were executed in this pass at the current lines. Rows marked "carried" were run in report 5 against the same test text; the only change since is the one-line shift from the inserted wrapper line (the tests' assertions are unchanged), and I did not rerun them.

| item (test file) | break | failing assertion | status |
|---|---|---|---|
| :167 test def (first test) | question-bot.sh `echo "$sig" > "$sigfile"` moved above the `$(cat "$took")` check | :157 `bot.signature == holder_signature` (via traceback :168 -> :157) | run now |
| :177 test def (--only test) | question-bot.sh `--only` record write moved above the check | :158 `assertIsNone(bot.only)` (traceback :178 -> :158) | run now |
| :169 | loss path `exit 1` changed to `exit 0` | :162 `assertNotEqual(returncode, 0)` (traceback :169 -> :162) | run now |
| :178 | same `exit 1` -> `exit 0` break | :162 (traceback :178 -> :162) | run now |
| :157 | sig write moved above the check | :157 | run now |
| :158 | --only write moved above the check | :158 | run now |
| :162 | `exit 1` -> `exit 0` | :162 | run now |
| :144 | held check flipped to `== held`, so the uncontended start fails | :144 returncode 0 | carried |
| :156 | sig drops `${list[@]}`, so loser and holder signatures are equal | :156 `assertNotEqual(holder_signature, own_signature)` | carried |
| :163 | loss path also prints `started` to stdout | :163 `assertNotIn("started")` | carried |
| :164 | message changed to "lock lost" | :164 `assertIn("another bot took the bot lock")` | carried |
| :165 | loss path writes `"$wrapper"` to `$pidfile` | :165 recorded pid is the live holder | carried |
| :173 | `stop` skips the kill when the registry has THIRD, later `start` exits "runs outside this session's view" | :173 returncode 0 | carried |
| :174 | success text changed to `launched` | :174 `assertIn("started")` | carried |

Stated choice, rejected alternative: "the loser must not write its records." The alternative writes the signature or `--only` record before the check; the :157 and :158 rows break it.

The new `wrappers.append` at :145 is not a `mutation-items.sh` item (not an assertion). Dropping it leaves all tests passing: `self.script("stop")` already stops that bot, and the teardown only needs the line if `stop` fails to. Reported as asked by the Rework; it is a safety net, not something a break can fail.

## Invariant check
Merging stays gated: test-only change, no PR path touched.

## Unverified assumptions
No additions.

## Out-of-scope findings
None.

## Verdict
verdict: needs_review
tip: b33d2dbf8f333695867978812b9c5b2384f55996
