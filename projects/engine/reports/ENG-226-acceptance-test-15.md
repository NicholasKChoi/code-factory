# ENG-226 acceptance-test report 15

- Branch eng-226-bot-drive-end-post, checkout `$FACTORY_DIR/worktrees/eng-226-bot-drive-end-post`, tip 48f4e22674aa46dcd4efb2f49458208cd48b480b (clean, no edits by me).
- Dependencies ENG-225 and ENG-223 are already in `origin/main`; the diff against it holds only ENG-226 files.

## Tests written

None. The implementer's `tests/acceptance/test_drive_end_sweep.py` (19 tests, added in the diff) covers every ticket criterion observable through the bot subprocess boundary:

- first sweep and restart silent; each end after the start posts once; pauses with their own time; non-pause running log silent
- interrupted then ended; another drive's lock never reposts; superseded log never posts; two projects, one post each
- failed read, failed post, failed record write logged once; deleted log and unlistable folder
- a failing sweep or missing transport still takes every request; summarize off the event loop; old `request_loop` arguments run no sweep
- notice list order, handoffs once, cap with `…and <k> more`, overlong header; record file under per-user state dir, `HOME` fallback, unparseable record, interrupted write

The `post_message` send arguments, the thread URL helper, and the `start_up` mapping criteria are pinned by `bot/tests/test_discord.py` (`test_post_message_goes_to_the_channel_pinging_only_the_owner`, `test_a_project_dir_served_by_two_boards_gets_its_first_boards_transport`). Those are the implementer's unit tests and need discord.py. The guide-wording criterion is read by review, and no test asserts wording (CLAUDE.md). I wrote no duplicate.

## Run (one `run.sh` call each, `commands.acceptanceSetup` empty)

- `python3 -m unittest discover -s tests/acceptance -p test_drive_end_sweep.py`: 19 run, 19 OK, 0 skipped.
- `python3 -m unittest discover -s tests/acceptance -p test_take_request.py` (existing test for the touched request_loop): 16 run, OK.
- `python3 -m unittest discover -s bot/tests` (`commands.unit`): 160 run, OK, 63 skipped.

## Skipped tests

The 63 skips are in `bot/tests/test_discord.py` and other discord-dependent classes (`skipIf(discord is None, "discord.py not installed")`). The cause is the missing `discord.py`, which `REPO.md` `## Tooling gaps` names as unavailable in the factory environment (CI installs it). That is a permitted, stated condition and does not block. The acceptance spec uses a stand-in `discord` module and has no skips.

## Mutation checks

None required: I added and changed no test, row, or assertion, so no scratch `mutate-<id>` was created and no `tree-record.sh` pair was taken. The task checkout was only read and run.

## Failures

None.

## Criteria not expressible in this harness

- The `docs/guide.md` wording criterion (review reads it; CLAUDE.md forbids wording tests).
- The `post_message` and `start_up` mapping criteria need discord.py. The pinning tests are in bot/tests and were skipped locally, so they ran only as skips here.

## Verdict
verdict: PASS
tip: 48f4e22674aa46dcd4efb2f49458208cd48b480b
