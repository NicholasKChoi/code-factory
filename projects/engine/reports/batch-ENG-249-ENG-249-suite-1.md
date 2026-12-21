# Suite gate: batch ENG-249-ENG-249

Top of stack: `05c702bec38085f6f34de55ceee0e3d67cc615ad` (branch `eng-249-manage-drive-next-checkouts-pointers`, base `main`, milestone M6).
Scratch checkout: `suite-ENG-249-ENG-249` (created from the SHA with the top branch listed, removed after this report).

## Runtime

- Declared runtime files (`engines`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, `go.mod`): none present in the repo. Nothing to compare.
- Installed: Python 3.12.3 (through `run.sh`, `commands.shellSetup` empty).
- `commands.codegen`, `commands.acceptanceSetup`, `commands.shellSetup`: all empty, so no setup or codegen step ran.

## Command run

`python3 -m unittest discover -s bot/tests` (`commands.unit`), run through `run.sh` in the scratch checkout. Log: `/tmp/suite-ENG-249-ENG-249/unit.log`. Verbose re-run for skip causes: `/tmp/suite-ENG-249-ENG-249/unit-v.log`.

Summary line: `Ran 160 tests in 7.058s` / `OK (skipped=63)`. Exit 0.

## Skipped tests (63)

All 63 skip with `discord.py not installed`. Cause is permitted and stated: REPO.md `## Tooling gaps` names `discord.py` (bot/requirements.txt) as not installed in a fresh sandbox, and says the discord bot tests skip without it locally and run in CI. The verdict stays PASS.

By class (all in `bot/tests/test_discord.py`):
- RequestLoopTest: 29
- DiscordTest: 15
- SlashTest: 6
- BootDriveTest: 4
- ProxyTest: 4
- StartupTest: 2
- DriveHookTest: 2
- DeferredDriveTest: 1

These 63 tests did not execute in this run. CI is where they run.

## Tree check

`git status --porcelain` after the run: empty. No codegen ran, so no generated files were added. The tree is clean.

## Failures

None.

## Environment

ok: no declared runtime version in the repo; the installed Python 3.12.3 has no version to mismatch.

## Verdict

verdict: PASS
sha: 05c702bec38085f6f34de55ceee0e3d67cc615ad
environment: ok
