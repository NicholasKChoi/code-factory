# Suite report: batch ENG-316 (ENG-316-ENG-316)

Branch: eng-316-simplify-rebases-independent-members
Top-of-stack SHA run: c6db768941cec73ee949f9f19b0778273405ee66
Base: origin/main
Scratch checkout: suite-ENG-316-ENG-316 (created at the tip with the top branch listed; removed after this report)

## Commands run

- `commands.shellSetup`: empty, so no setup step.
- `commands.codegen`: empty, so no codegen step.
- `commands.acceptanceSetup`: empty, so no setup step.
- `commands.unit`: `python3 -m unittest discover -s bot/tests`, run through `run-command.py` in the scratch.
  Log: `/tmp/code-factory-scratch/suite-ENG-316-ENG-316/unit.log`. A verbose rerun for skip reasons is in `unit-verbose.log` beside it.

Summary line: `Ran 163 tests in 7.117s` then `OK (skipped=66)`. Exit 0.

`git status --porcelain` in the scratch after the run: clean (no output).

## Skipped tests

All 66 skips are in `bot/tests/test_discord.py`, each with the reason `discord.py not installed`. A direct import check confirms `discord` is absent in this sandbox (`ModuleNotFoundError`).

The cause is a permitted skip: `REPO.md` `## Tooling gaps` names `discord.py` (bot/requirements.txt) as not installed in a fresh sandbox, and states the condition (the discord bot tests skip without it locally and CI installs it). No setup export is involved. The skipped tests, by class:

- test_discord.DiscordTest (posting, threads, buttons, answers, attachments, deletes, follow-ups)
- test_discord.SlashTest (slash commands, refusals, control files)
- test_discord.RequestLoopTest (request sweeps, recovery, duplicate boards)
- test_discord.BootDriveTest and StartupTest (boot-time drive starts)
- test_discord.PluginCmdTest (lock.sh and drive.sh plugin command paths)
- test_discord.DriveHookTest (answer-triggered drive start)
- test_discord.ProxyTest (proxy and delete-delay environment)

Result for the 97 unskipped tests: all ok.

Coverage caveat for the owner: the discord-bot tests did not execute in this run. CI, which installs `discord.py`, is the run that exercises them.

## Failures

None.

## Environment

- No runtime version is declared in the repo: no `package.json`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod` at the scratch root. The installed Python is 3.12.3, which is what ran the suite. Nothing to mismatch against: `environment: ok`.
- Missing tool: `discord.py` (see Skipped tests). Install for a local run: `pip install -r bot/requirements.txt` in a venv (the sandbox lacks `python3-venv`, so this may need a different interpreter).

## Verdict

verdict: PASS
sha: c6db768941cec73ee949f9f19b0778273405ee66
environment: ok
