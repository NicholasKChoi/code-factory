# ENG-149 implementer-9 (Rework 1)

Ticket ENG-149, branch `eng-149-question-bot-only-one-board`, tip `b06a4333c0180437bde4369d2822f9c751a55363`, checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-149-question-bot-only-one-board`. Status: needs_review.

## Files touched
- `tests/acceptance/test_question_bot_only.py`: only file changed (one commit, "test: drop question-bot --only assertions no break fails first"). No script change.

## Required fixes (all ticked)
- [x] old :59 `served() == [extra]`: kept; break "registry" fails it first (now line 59).
- [x] old :72/:82: kept; break "launch-registry" fails line 72 and line 81 (old :82) with the pid checks passing.
- [x] old :77 pid-kept assertion: deleted; subTest renamed to "the same --only board reports running".
- [x] old :85: replaced with `self.assertEqual(self.only(self.board).returncode, 0)`; break "persist" now fails line 85 (the `served() == every` check, old :86).
- [x] old :117 `assertNotIn("skipped:")` in the served-board subTest: deleted.
- [x] old :201 registry unchanged: kept; break "add-registry" fails it (line 199 now).
- [x] old :210 `assertFalse(bot_running())` in usage rows: deleted.
- [x] old :247-248 (`skipped` check and `stub_calls() == []` in `test_a_manual_project_skips_before_the_refusal`): both deleted; the returncode 0 check remains.

## Tests
`python3 -m unittest discover -s tests/acceptance -p test_question_bot_only.py`: 18 tests, OK. Lint step `py_compile tests/acceptance/*.py`: pass.

## Mutation checks
Ran in the `mutate-149` scratch (created with `checkout.sh scratch` at the tip before the last deletion (the :247 deletion came after the breaks and touches no line a break targets); nothing to provision). `tree-record.sh` on the task checkout before and after: hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, empty listing, identical. Each break reset with `git checkout -- scripts/question-bot.sh` and `git diff --exit-code` returned 0. Scratch removed. Runner at `/tmp/claude-1000/-home-choin-git-code-factory/2465ea04-d6fd-4efa-9054-f9dca9acc9cb/scratchpad/mut.py`.
- `scripts/question-bot.sh` `boards_list` `if [[ -n $only_board ]]` -> `if false` (rejected alternative: registry served): fails `test_an_unregistered_board_is_not_added` line 59, the replace test subTests at lines 71 and 80, serves-named-board line 51.
- sig from `only_board` but launch with registry list (`mapfile` reglist, setsid call uses `${reglist[@]}`): fails line 59, 72, 81, 51; pid checks pass.
- add board to the registry on `--only` (`grep -qxF || echo >> $boards` in the `--only` branch): fails line 60 (`test_an_unregistered_board_is_not_added`) and line 199 (both rows of the non-manual start test).
- `--only` persists for later starts (`boards_list` reads `$onlyfile` when `only_board` is empty): subTest "a plain start serves every registered board again" fails at line 85 (`served() == every`) after `returncode == 0` passes.

## Doc claims
None added. The only prose change is a subTest name, "the same --only board reports running", which the remaining `assertIn("running")` checks.

## Codegen/build/lint
No codegen or build configured. py_compile of `tests/acceptance/*.py` passed; the script was not changed.

## Invariants
No production change; no adjacent invariant touched.

## Unverified assumptions
None added.

## Out-of-scope findings
None.
