# Suite report: batch ENG-310-ENG-310

Ticket: ENG-310 (migration 021 prune), branch `eng-310-migration-021-prune`, base `origin/main`.
Top-of-stack SHA run: `192e98b1048ac60f070404e54f0d086921e0db13` (confirmed at HEAD of the scratch checkout).

## Run

- Scratch checkout: `suite-ENG-310-ENG-310` at `192e98b1048ac60f070404e54f0d086921e0db13`, top branch `eng-310-migration-021-prune` listed. Created by `checkout.py scratch`, exit 0.
- `commands.shellSetup`: empty. `commands.codegen`: empty. `commands.acceptanceSetup`: empty. So the run is the unit command alone, with no setup or codegen step.
- `commands.unit` run in full: `python3 -m unittest discover -s bot/tests`, via `run-command.py`.
- Log: `$TMPDIR/suite-ENG-310-ENG-310/unit.log` (`/tmp/claude-1000/suite-ENG-310-ENG-310/unit.log`), outside the scratch and `worktreeRoot`.
- Summary line: `Ran 163 tests in 7.117s` / `OK (skipped=66)`, exit 0.
- Scratch tree after the run: `git status --porcelain` empty. No codegen ran, so no dirty-tree failure is possible.

## Skipped tests

66 tests skipped, all in `bot/tests/test_discord.py`, all with the cause `discord.py not installed`. Verbose run (`discover -v`) confirms that every skip has this one cause. The classes are `RequestLoopTest`, `BootDriveTest`, `SlashTest`, `DiscordTest`, `DriveHookTest`, `StartupTest`, `PluginCmdTest`, `ProxyTest`, and `DeferredDriveTest`.

The cause is permitted: `REPO.md` `## Tooling gaps` names `discord.py` (bot/requirements.txt) as not installed in a fresh sandbox, and states that the discord bot tests skip locally and run in CI, which installs it. So the verdict stays PASS. These 66 tests were not executed by this gate. CI, which installs `discord.py`, is where they run.

## Environment

- No runtime version is declared in the repo: there is no `engines`/`package.json`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod`.
- Installed: Python 3.12.3 (checked through `run-command.py`), and Node v24.22.2. Neither is declared in a repo runtime file.
- `.github/workflows` pins `python-version: "3.12"`, and the installed Python 3.12.3 matches it.
- Result: `environment: ok`.

## Result

PASS: `python3 -m unittest discover -s bot/tests` exited 0 with 97 tests run and 66 skipped for the permitted `discord.py` cause. No failures.

## Verdict

verdict: PASS
sha: 192e98b1048ac60f070404e54f0d086921e0db13
environment: ok
