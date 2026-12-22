# Suite report: batch ENG-264, ENG-265

Top-of-stack SHA: fe67cc9ef71f1e663c45219f8eefc5f2d76f3bd5 (branch eng-265-script-resolver, base origin/main).
Scratch checkout: `checkout.sh scratch` at that SHA, with the top branch listed. Removed after this report.

## Command run

- `commands.codegen`: empty, not run.
- `commands.acceptanceSetup`: empty, not run.
- `commands.unit`: `python3 -m unittest discover -s bot/tests`, run through `run.sh` in the scratch checkout.
  Log: `/tmp/factory-scratchpad/suite-ENG-264-ENG-265/unit.log`.
- Verbose rerun (`python3 -m unittest discover -v -s bot/tests`) to read each skip's cause. Log:
  `/tmp/factory-scratchpad/suite-ENG-264-ENG-265/unit-verbose.log`.
- `commands.acceptance` is not part of this suite's command set, so it was not run.

Summary line: `Ran 163 tests in 7.100s` / `OK (skipped=66)`. Exit 0.

## Tree state

`git status --porcelain` in the scratch checkout after the run: empty. HEAD is still fe67cc9.

## Skipped tests

All 66 skips have the cause `discord.py not installed`. This is a permitted cause: `REPO.md` `## Tooling gaps` names `discord.py` as unavailable in the factory sandbox and states the condition (CI installs it and runs these tests). The skips are in the bot's Discord tests (`test_discord`):

- BootDriveTest: 4
- DiscordTest: 15
- DriveHookTest: 2
- PluginCmdTest: 3
- ProxyTest: 4
- RequestLoopTest: 29
- SlashTest: 6
- StartupTest: 2
- one further test whose verbose line names DeferredDriveTest (docstring line: "The bot half of the bot-to-loop chain, joined to the loop half")

No other skip occurred. `test_intake.IntakeTest.test_each_kind_has_its_tag_and_a_repeat_is_skipped` ran and passed. Every skip is listed by name in unit-verbose.log.

## Environment

No runtime version is declared in the scratch checkout: there is no `package.json`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod`. There is nothing to compare, so no mismatch. `environment: ok`.

## Failures

None.

## Result

PASS: the unit suite ran in full (exit 0), every skip has a permitted cause, and the tree stayed clean.

## Verdict

verdict: PASS
sha: fe67cc9ef71f1e663c45219f8eefc5f2d76f3bd5
environment: ok
