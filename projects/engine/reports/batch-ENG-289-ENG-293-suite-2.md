# Suite report: batch ENG-289, ENG-293

Top of stack: `fba62d17b001ed607faabf1c5745ef173755cb92` (ENG-293, branch `eng-293-port-discovery`).
Scratch checkout: `worktrees/suite-289-293` at that SHA, created with the top branch listed.

## Command run

`commands.unit` from REPO.md, run through `scripts/run.sh` with no setup, codegen, or acceptance setup
(`shellSetup`, `codegen`, `acceptanceSetup` are all empty in REPO.md):

    python3 -m unittest discover -s bot/tests

Log: `/tmp/suite-scratch-ENG-289-ENG-293/suite-ENG-289-ENG-293/unit.log`

Summary line: `Ran 163 tests in 7.088s` / `OK (skipped=66)` (exit 0).

`commands.build` and `commands.lint` were not run; `commands.unit` is set.

## Tree state

`git status --porcelain` in the scratch after the run: empty. Clean.

## Skipped tests (66)

Every skip has the cause `discord.py not installed`. REPO.md `## Tooling gaps` names `discord.py`
(bot/requirements.txt) as not installed in a fresh sandbox and states the condition (the discord bot
tests skip locally, CI installs it), so these are a permitted stated skip. All 66 are in
`bot/tests/test_discord.py`, in these classes: BootDriveTest (4), DiscordTest (13), DriveHookTest (2),
PluginCmdTest (3), ProxyTest (4), RequestLoopTest (30), SlashTest (6), StartupTest (2), and one
DeferredDriveTest test whose name the log wraps across lines. The full list is in the verbose run
(`discover -v`). No skip had any other cause.

## FAIL list

None.

## Environment

No runtime version file is declared in the scratch (no `engines`, `.nvmrc`, `.node-version`,
`.python-version`, `.tool-versions`, or `go.mod`). Installed: Python 3.12.3 (`python3 --version`
through run.sh). Nothing to compare, so no mismatch.

## Verdict

verdict: PASS
sha: fba62d17b001ed607faabf1c5745ef173755cb92
environment: ok
