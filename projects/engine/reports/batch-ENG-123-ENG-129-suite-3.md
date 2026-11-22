# Suite gate: batch-ENG-123-ENG-129 (branch eng-128-question-bot-start-unreachable-and-manual)

Verdict: PASS for the runnable unit suite. 114 tests ran, 0 failed, 37 skipped. The 37 skips are the
discord bot tests, which need `discord.py` (not installed in this sandbox; CI installs it). They did not run here.

- Batch: batch-ENG-123-ENG-129 (ENG-123 through ENG-129; this run tests the ENG-128 branch only)
- Branch: eng-128-question-bot-start-unreachable-and-manual
- Tested SHA: 355914977cf691df0b83e145a696fdd5b36f9126
- Scratch: `worktrees/suite-ENG-123-ENG-129-b` (removed after this report)

## Commands

- `commands.unit` (`python3 -m unittest discover -s bot/tests`), run through `run.sh` on the scratch:
  `Ran 114 tests in 6.560s`, `OK (skipped=37)`, exit 0.
  Log: `/tmp/suite-ENG-123-ENG-129/suite-ENG-123-ENG-129.unit.log`
- `commands.acceptanceSetup`: empty, not run.
- `commands.codegen`: empty, not run.
- `commands.build` and `commands.lint`: not run. `commands.unit` is set, so the fallback did not apply.
- `commands.acceptance`: not run. Only acceptance-test runs it (common.md Processes).

## Failures

None.

## Skipped tests (environmental)

- 37 tests in `bot/tests/test_discord.py` skip with `discord.py not installed`. Example names:
  `test_discord.BootDriveTest.test_a_failing_project_does_not_stop_the_next`,
  `test_discord.RequestLoopTest.test_a_request_is_removed_then_started_once`,
  `test_discord.SlashTest.test_a_filing_writes_no_backlog_and_starts_no_drive_itself`.
- Classification: environmental. REPO.md `## Tooling gaps` documents this. CI installs `bot/requirements.txt`
  and runs them there. The manager or owner should confirm CI's run of this SHA before merge, because this
  gate did not execute those tests.

## Working tree

- `git status --porcelain` after the run: empty. The tree is clean.
- The log is outside the scratch, so it does not dirty the tree.

## Environment

- No runtime version is declared. `package.json`, `.nvmrc`, `.node-version`, `.python-version`,
  `.tool-versions`, and `go.mod` are all absent from the checkout. `commands.shellSetup` is empty. No mismatch check applied.
- `discord.py` is missing: `ModuleNotFoundError: No module named 'discord'`. Install command, per REPO.md:
  `pip install -r bot/requirements.txt` in a venv that has `python3-venv` (the sandbox lacks it).
  The tests need that to run locally.
