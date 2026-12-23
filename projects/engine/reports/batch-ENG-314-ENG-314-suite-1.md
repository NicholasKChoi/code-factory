# Suite gate: batch ENG-314-ENG-314

Branch: eng-314-stale-body-repo-no-slash (base origin/main)
Tip run: b49313ed3e9872380e2004f34eaa240ad2dc6af4
Scratch: suite-ENG-314-ENG-314 (checkout.sh scratch, detached at the tip)

## Command run

- `commands.shellSetup`: empty. `commands.codegen`: empty, so no codegen step. `commands.acceptanceSetup`: empty, so no setup step.
- `commands.unit` (run through `run-command.py`, output at `/tmp/code-factory-scratch/suite-ENG-314-ENG-314/unit.log`):
  `python3 -m unittest discover -s bot/tests`
- Summary line: `Ran 163 tests in 7.085s` / `OK (skipped=66)`, exit 0.
- Verbose rerun (`unit-verbose.log` in the same scratch dir) confirmed the 66 skips are all `discord.py not installed`.

## Skipped tests

All 66 skips are in `bot/tests/test_discord.py` and share one cause: `discord.py not installed`. `REPO.md` `## Tooling gaps` names `discord.py` (bot/requirements.txt) as not installed in a fresh sandbox and says the discord bot tests skip without it locally, while CI installs it. That is a permitted, stated cause, so the verdict stays PASS. Classes covered: RequestLoopTest, SlashTest, DiscordTest, BootDriveTest, DriveHookTest, PluginCmdTest, StartupTest, ProxyTest. The full list is in `unit-verbose.log`.

Note: `commands.unit` covers the bot tests only. The acceptance suite (`commands.acceptance`) is not part of this gate's command and was not run here.

## Tree state

`git status --porcelain` after the run is empty. The tree is clean and HEAD is still b49313ed3e9872380e2004f34eaa240ad2dc6af4.

## Environment

- No runtime version is declared in the repo (no `engines`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod`). Installed: Python 3.12.3. Nothing to compare against: `environment: ok`.

## Failures

None.

## Verdict
verdict: PASS
sha: b49313ed3e9872380e2004f34eaa240ad2dc6af4
environment: ok
