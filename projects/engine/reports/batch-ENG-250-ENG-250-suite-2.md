# Suite report: batch ENG-250 (suite-ENG-250-ENG-250)

- Branch: eng-250-batch-py-batch-gate-step-1 (base main)
- Ran at SHA: 3c2564a0dbc1fe39b2fcfc5b463820e76d0bde43
- Scratch checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/suite-ENG-250-ENG-250 (created by checkout.sh scratch, exit 0)

## Commands

- commands.shellSetup: empty. Nothing loaded before the run.
- commands.codegen: empty. Not run; no codegen step, so the tree check below is the plain post-run check.
- commands.acceptanceSetup: empty. Not run.
- commands.unit (run exactly, through run.sh):
  `python3 -m unittest discover -s bot/tests`
  Log: /tmp/scratchpad/suite-ENG-250-ENG-250/unit.log
  Summary: `Ran 160 tests in 7.121s` / `OK (skipped=63)`, exit 0.
- Verbose rerun to capture skip causes (same command with `discover -v`), log: /tmp/scratchpad/suite-ENG-250-ENG-250/unit-verbose.log. Result: 97 ok, 63 skipped, 0 failures, 0 errors.

## Skipped tests

All 63 skips have one cause: `discord.py not installed`. The skipped tests are in the bot test modules (the question-board and bot-sync cases, among them `test_each_command_defers_runs_control_and_follows_up_publicly`, `test_post_message_goes_to_the_channel_pinging_only_the_owner`, `test_owner_reply_in_thread_records_answer`, and the rest of the discord-bound cases). REPO.md `## Tooling gaps` names `discord.py` (bot/requirements.txt) as not installed in a fresh sandbox and says the discord bot tests skip without it locally, with CI installing it. That is a stated, permitted cause, so the skips do not make this a BLOCKER. Skips are listed here, not counted as passes; the 97 passing tests are the only ones that ran.

## Tree check

`git status --porcelain` in the scratch after the run: empty output, exit 0. Clean.

## Environment

- No runtime version file is declared: no `engines` (no package.json), `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod` in the checkout. Nothing to compare.
- Installed: Python 3.12.3 (`python3 --version`, via run.sh).
- Result: environment: ok.

## Failures

None.

## Verdict block

Result: PASS, with the 63 discord.py skips listed above under the permitted cause.

## Verdict

verdict: PASS
sha: 3c2564a0dbc1fe39b2fcfc5b463820e76d0bde43
environment: ok
