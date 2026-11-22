# ENG-136 implementer 5 (rework 1)

Ticket ENG-136, branch eng-136-remove-bot-discovery-loop, tip 1428e6ba2d192ef2cd1fde6b22779a6907193601 (parent 4544bf9), checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-136-remove-bot-discovery-loop. Own-commit check skipped: the checkout has no origin/<branch> ref.

## Files touched
- bot/tests/test_discord.py: StartupTest moves `assertEqual(len(tasks), 1)` to right after `run.start_up(...)` and before `await asyncio.gather(*tasks)`.
- docs/guide.md: discovery paragraph clause replaced with the review-4 text verbatim.
- bot/run.py: module docstring lines 14-16 replaced with the four review-4 lines verbatim (max line length now <= 105).
- Ticket: four Rework 1 boxes ticked.

## Tests
- `python3 -m unittest discover -s bot/tests` in the task checkout: 113 run, OK, 36 skipped (no discord.py there).
- In the mutate scratch with discord.py 2.4.0: 113 run, OK, 0 skipped.
- Lint (bash -n, py_compile): clean. No codegen/build set.

## Pre-existing tests edited
- test_discord.py:StartupTest.test_heartbeat_first_boot_drives_before_the_request_loop: the len assertion moved before the gather. No assertion text changed. Allowed by the Rework 1 checklist.

## Doc claims
- docs/guide.md: "every drive the question bot starts (at its boot, on an answer, or for a drive request) is one such loop start, so discovery runs with no terminal open whenever the bot starts a loop (see `driveOnAnswer` below)." True per bot/run.py start_up (boot drives), the answer hook, and the request loop, each launching drive-loop.sh; text is review-4's verbatim.

## Mutation checks
Ran in the `mutate-ENG-136` scratch (discord.py provisioned with `uv venv .venv` and `uv pip install -r bot/requirements.txt` there; no pip in the sandbox, uv is available). Task-checkout status listing (empty) and tracked-diff hash (e69de29bb2d1d6434b8b29ae775ad8c2e48c5391) taken before and after: identical. Scratch removed. Each break run with `-k StartupTest`, then `git checkout -- bot/run.py` and `git diff --exit-code` clean.
1. bot/run.py:201 (before the request-loop append) added `tasks.append(asyncio.create_task(asyncio.sleep(3600)))`, a never-finishing task standing in for the base's discovery loop. Fails `assertEqual(len(tasks), 1)` with `AssertionError: 2 != 1`, no hang (3 subtests failed). This is the rejected alternative, a discovery task still appended.
2. bot/run.py:197-200 moved `booted = await start_boot_drives(boards)` above the board-sync loop. Fails the `calls` list assertion (diff shows `'boot'` before the board entries); covers the changed list without `"discovery"`.
The `assertIs(calls[-1][1], booted)` assertion is unchanged and was not edited.

## Invariant check
Unchanged and upheld: answer hook and start_up order untouched; docs agree with commands/manage.md on loop-start discovery; no merging behavior touched; no plugin paths added.

## Unverified assumptions added
None.

## Out-of-scope findings
None.

## Status
needs_review
