# Suite report: batch ENG-276-ENG-276 (branch eng-276-port-checks-evidence)

## Run

- Scratch checkout: `suite-ENG-276-ENG-276` at `8c1098d3791e3218182396842371e59089b45090` (branch `eng-276-port-checks-evidence` listed so the SHA resolved).
- Command: `commands.unit` = `python3 -m unittest discover -s bot/tests`, run through `scripts/run.sh`. `commands.shellSetup`, `commands.codegen`, and `commands.acceptanceSetup` are all empty, so no setup or codegen step ran.
- Log: `/tmp/suite-ENG-276-ENG-276/unit.log`. A second verbose run (same command plus `-v`, used only to read skip causes) is at `/tmp/suite-ENG-276-ENG-276/unit-verbose.log`.
- Summary line: `Ran 163 tests in 7.109s`, `OK (skipped=66)`, exit 0.
- Tree after the run: `git status --porcelain` is empty. No codegen ran, so nothing dirty.

## Skipped tests

All 66 skips have one cause: `discord.py not installed`. `python3 -c "import discord"` raises `ModuleNotFoundError`. This is the tooling gap that REPO.md `## Tooling gaps` names: "`discord.py` (bot/requirements.txt) is not installed in a fresh sandbox; the discord bot tests skip without it locally (CI installs it)." The skip is therefore a permitted, stated cause. `commands.shellSetup` is empty, so no factory config provided discord.py here. The skipped tests, all in `bot/tests/test_discord.py`:

- RequestLoopTest: 29
- DiscordTest: 15
- SlashTest: 6
- ProxyTest: 4
- BootDriveTest: 4
- PluginCmdTest: 3
- DriveHookTest: 2
- StartupTest: 2
- one more test in a `DeferredDriveTest` (The bot half of the bot-to-loop chain, joined to the loop half), whose skip is the same cause

These tests did not run in this environment. CI installs discord.py and runs them there; this run does not cover them.

## Failures

None.

## Environment

No runtime version is declared in the repo: there is no `engines` key in a `package.json` (none exists), and no `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod`. Nothing to compare the installed Python against, so no mismatch. Installed Python runs the suite without error.

## Result

PASS. The suite ran on the stated SHA and passed (163 tests, 0 failures). The 66 skips have the stated cause from REPO.md `## Tooling gaps`, so the verdict stays PASS, and the skipped tests are listed above.

## Verdict

verdict: PASS
sha: 8c1098d3791e3218182396842371e59089b45090
environment: ok
