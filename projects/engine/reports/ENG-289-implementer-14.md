# ENG-289 implementer 14 (Rework 1)

- Ticket: `tickets/ENG-289-port-lock.md`, Rework 1 (review 13). Both Required-fixes boxes are ticked.
- Branch `eng-289-port-lock`. Tip `82e191a02d5dc439b221cf3878ea9404f2e452c5`. The previous tip was `9ba79e6`, and this pass added one commit on top of it.
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-289-port-lock`.
- `checkout.sh task` reused the checkout at `9ba79e6`. The checkout has no `origin/eng-289-port-lock` ref, so the own-commit check was skipped by rule, and the tip did not move.

## Files touched

- `tests/acceptance/test_design_ahead.py`: new `AdoptTest.test_a_failed_lane_lock_read_exits_1_naming_lock_py`.
- `bot/tests/test_discord.py`: `test_a_failed_lock_read_does_not_hold_the_request_back` now binds `assertLogs(...) as logs`. A `logged` column holds each row's expected warning, and the test asserts that some `logs.output` entry contains it.

## Tests

- `python3 -m unittest discover -s tests/acceptance -p test_design_ahead.py`: 14 tests, OK.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`), run with discord.py 2.4.0 installed by `uv pip install --target /tmp/implementer-ENG-289/pydeps` and put on `PYTHONPATH`: 163 tests, OK. The edited case ran and passed; it was not skipped.
- Invariants these tests encode:
  - When design-ahead's `lock.py status --lane design` read fails, `adopt` exits 1, and its stderr names `lock.py status failed`.
  - When the bot's lock status read fails, it logs `lock.py status failed for `.
  - When the bot's yield read fails, it logs `lock.py yield-requested failed for `.
  - In both bot cases, the request is still not held back.

## Pre-existing tests edited

- `bot/tests/test_discord.py:test_a_failed_lock_read_does_not_hold_the_request_back`:
  - I added the `logged` column and bound the `assertLogs` context.
  - I added an assertion on the message.
  - No existing assertion changed.
  - Rule: Rework 1 Required fixes item 2 (criterion 83).

## Doc claims

None. I added no doc or comment sentence. The only comment touched is the test's table legend (`# name, ..., the warning logged`).

## Mutation checks

Built from `bash mutation-items.sh <task checkout> origin/main` at the tip:
`at 82e191a02d5dc439b221cf3878ea9404f2e452c5 a101a685ed2fd13d`

- Rows for items this pass did not add or change come from reports 7 and 12.
- Since `9ba79e6`, only lines after `test_discord.py:1063` and after `test_design_ahead.py:128` changed. No carried item sits at or after those lines in those files, so every carried item keeps its line and text.

Where and how the breaks ran:
- Every break ran in the `mutate-ENG-289` scratch. It was created with `checkout.sh scratch "$PROJECT_DIR" mutate-ENG-289 eng-289-port-lock eng-289-port-lock` at `82e191a`.
- The task checkout had no uncommitted change, so nothing was copied in.
- Provisioning: the only dependency was discord.py, installed into `/tmp/implementer-ENG-289/pydeps` and used through `PYTHONPATH`. Nothing was linked into the task checkout.
- After each break I ran `git checkout -- <file>` and `git diff --exit-code`, and both were clean.
- `tree-record.py` on the task checkout printed `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` with no status lines, both before the scratch was created and after it was removed. The two match.

| item | break | failing assertion |
|---|---|---|
| bot/tests/test_discord.py:1085 | `bot/run.py:218` `log.warning("lock.py status failed for ...")` -> `pass`. All three status rows fail with "no logs of level WARNING"; the traceback points at the `with` statement that starts on 1084 | bot/tests/test_discord.py:1084 |
| bot/tests/test_discord.py:1088 | `bot/run.py:218` `"lock.py status failed for"` -> `"lock.sh status failed for"` (the base spelling) fails the 3 status rows. `bot/run.py:226` `"lock.py yield-requested failed for"` -> `"lock.sh yield-requested failed for"` fails the `yield-requested exits 2` row | bot/tests/test_discord.py:1088 |
| tests/acceptance/test_design_ahead.py:129 | `scripts/design-ahead.py:194` `"lock.py status failed: %s"` -> `"lock.sh status failed: %s"` | tests/acceptance/test_design_ahead.py:136 |
| claim tests/acceptance/test_design_ahead.py:129 | "a failed lane lock read": `design-ahead.py:207` `holder = lane_holder(project)` -> `holder = None`, so no read happens and the exit is 0 | tests/acceptance/test_design_ahead.py:135 |
| claim tests/acceptance/test_design_ahead.py:129 | "exits 1": `design-ahead.py:193` a failed status read returns `None` (no lock is treated as held) instead of raising, so the exit is 0 | tests/acceptance/test_design_ahead.py:135 |
| claim tests/acceptance/test_design_ahead.py:129 | "naming lock_py": `design-ahead.py:194` `lock.py` -> `lock.sh` (the base spelling) | tests/acceptance/test_design_ahead.py:136 |
| tests/acceptance/test_design_ahead.py:135 | `design-ahead.py:193` a failed status read returns `None` instead of raising | tests/acceptance/test_design_ahead.py:135 |
| tests/acceptance/test_design_ahead.py:136 | `design-ahead.py:194` `lock.py` -> `lock.sh` | tests/acceptance/test_design_ahead.py:136 |

The breaks for stated choices: the `.py` spelling is the stated choice, and the rejected alternative, the base's `.sh` spelling, is the break in rows 1088, 129, and 136.

## Codegen, build, lint

- Codegen and build are not set in REPO.md.
- `commands.lint` passed in full through `run.sh`: bash -n, py_compile, shellcheck, `test_allow_coverage` (20 OK), `test_load_budget` (8 OK), and migration-check.

## Invariant check

All five invariants hold. This pass changed only two test files. No prompt, state format, bot runtime code, or gh call changed.

## Unverified assumptions added

None.

## Defects fixed in code this ticket adds or changes

None. The review findings were gaps in the tests, not in the code.

## Out-of-scope findings

None new.

## Verdict
verdict: needs_review
tip: 82e191a02d5dc439b221cf3878ea9404f2e452c5
