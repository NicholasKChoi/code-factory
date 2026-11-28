# ENG-167 acceptance-test report

Branch `eng-167-rebased-pr-restarts-babysitting`, tip d5d9078dbecb1a56f77c7f930ebc6fe7404a5a5f.

## Tests written

None. `tests/acceptance/test_babysit_start.py`, added by the implementer, already covers every criterion that can be observed through the script boundary:

- start at the first listed entry, for all three callers, including single-entry walks;
- the head check on every entry;
- skips by `babysit` and by `--in-flight`, and the read order that goes with them;
- start-path and REPO.md read failures;
- usage errors.

`tests/acceptance/test_allow_coverage.py` covers the allow rule. No commit was made, so the tip is unchanged. `commands.lint` was not run, since I wrote no files.

## Run results (task checkout, harness ran)

- `test_babysit_start.py`: 8 tests, OK.
- `test_allow.py` and `test_allow_coverage.py`: 23 tests, OK.
- `test_pass_context.py`: 16 tests, OK.
- `test_rebase.py`: 24 tests, OK.

`commands.acceptanceSetup` is empty. I ran the spec files by pattern with `python3 -m unittest discover -s tests/acceptance -p <file>`. I did not run the full suite.

## Mutation checks

All breaks ran in the `mutate-ENG-167` scratch, created with `checkout.sh scratch`. The scratch needed no provisioning: the harness is stdlib Python and there is no codegen or setup command. Each break was applied with a script, run against the spec file, then reset with `git checkout -- <file>` followed by `git diff --exit-code`. Each reset was clean.

`tree-record.sh` on the task checkout gave the same output before and after: hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, with no status lines. The scratch was removed.

Every break failed the item it targets on its own check. The breaks are in `scripts/babysit-start.sh` unless noted. Symbol names are given instead of line numbers.

| Break | Item it failed |
|---|---|
| start at the last entry instead of the first (final `print`) | StartTest rows "direct, three children", "direct, two children above the lowest", "update-push, pushed PR then children", "fixed, FIXED PR then children". This is the rejected alternative to "start at the first listed entry". |
| the single-entry walk prints no start | StartTest rows "direct, one child", "update-push, pushed PR only", "fixed, FIXED PR only" |
| check only the first entry (`zip(branches[:1], shas[:1])`) | HeadCheck rows "higher entry differs", "higher entry absent", "two entries stale". This is the rejected alternative to "every entry is checked". |
| skip the first entry in the check (`zip(branches[1:], shas[1:])`) | HeadCheck row "first entry differs" |
| mismatch exit 3 changed to 1 | all four HeadCheck rows |
| `fixed` skipped when babysit is false | SkipTest `fixed` row |
| `update-push` not skipped when babysit is false | SkipTest `update-push` row |
| `direct` not skipped when babysit is false | SkipTest `direct` row, and the read-order rows "babysit false, branch with no graph row" and "babysit false, no graph or checkpoint" |
| in-flight check removed | both `test_in_flight_skips_direct` rows, and the in-flight read-order rows |
| skip line names only the first in-flight PR | the `['11', '12']` row |
| graph file read before the skip | read-order rows "babysit false, no graph or checkpoint" and "in flight, no graph or checkpoint" |
| graph row looked up before the skip | read-order rows "babysit false, branch with no graph row" and "in flight, branch with no graph row" |
| `--in-flight` accepted with any caller | usage rows "--in-flight with update-push" and "--in-flight with fixed" |
| repeated branch allowed | usage row "repeated branch" |
| sha minimum length 7 changed to 4 | usage row "sha too short" |
| sha accepts `g` | usage row "sha not hex" |
| `auto-merge` accepted as a caller | usage row "auto-merge caller" |
| `base-behind` accepted as a caller | usage row "base-behind caller" |
| no-entry check removed | usage row "no entry" |
| entry without `=` allowed | usage row "entry without =" |
| branch-name validation removed | usage row "bad branch name" |
| `--in-flight` number check removed | usage row "--in-flight not a number" |
| `--in-flight` value check removed | usage row "--in-flight without a value" |
| `--in-flight` after an entry allowed | usage row "--in-flight after an entry" |
| missing babysit treated as true | `test_repo_md_read_failures` row "babysit absent" |
| a missing REPO.md recreated with `babysit: true` | `test_repo_md_read_failures` row "no REPO.md" |
| two graph rows allowed for one branch (`len(mine) != 1` changed to `< 1`) | ReadFailure row "two graph rows share the branch" |
| PR cell check removed | ReadFailure rows "graph row has no PR" and "graph PR cell is not a number" |
| `headSha` non-string check removed | ReadFailure row "headSha is not a string" |
| non-object `openPRs` entry tolerated | ReadFailure row "openPRs entry is not an object" |
| `openPRs` non-object tolerated | ReadFailure row "openPRs is not an object" |
| unreadable checkpoint tolerated | ReadFailure rows "checkpoint is not JSON" and "no checkpoint" |
| a missing graph tolerated (stub rows for every branch) | ReadFailure row "no graph" |
| "listed branch has no graph row" | failed by the no-entry break, and by the read-order breaks above where the check is run on the start path |
| `scripts/allow.sh`: the `babysit-start.sh` rule removed | `test_allow_coverage.test_every_prompt_call_is_allowed_or_exempt` |

Two of my first breaks were bad. A `touch` replacement for the REPO.md check and an `entries=(...)` override for the no-entry check were too coarse. I redid them as the two rows above ("a missing REPO.md recreated with `babysit: true`" and "no-entry check removed").

## Criteria not expressible in this harness

The prose criteria for `commands/manage.md` need no test, since CLAUDE.md forbids tests on prompt wording. The same goes for the two scenario criteria, the `docs/guide.md` row, and the statements-agree criterion. Those are for review. The script's decisions behind them are pinned above.

## Failures

None.

## Verdict
verdict: PASS
tip: d5d9078dbecb1a56f77c7f930ebc6fe7404a5a5f
