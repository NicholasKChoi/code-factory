# Suite report: batch ENG-238-ENG-238

Branch: eng-238-manage-limit-headroom (task ENG-238, base main)
Tip SHA run: 9aa49f755bd05db0f76648091385a349e2a36729
Scratch checkout: suite-ENG-238-ENG-238 (removed after this report)

## Command

- `commands.unit` run exactly: `python3 -m unittest discover -s bot/tests`, through
  `scripts/run.sh` in the scratch checkout. Exit 0.
- Log: `/tmp/suite-ENG-238-ENG-238/unit.log`. A second, verbose run (`-v`, same command plus the flag)
  wrote `/tmp/suite-ENG-238-ENG-238/unit-verbose.log`; it was used only to read the skip reasons.
- `commands.codegen` empty: no codegen step. `commands.acceptanceSetup` empty: no setup step.
- `commands.acceptance` is not part of this suite's verdict (the instruction names `commands.unit`).

## Summary line

`Ran 158 tests in 8.156s` / `OK (skipped=61)`

## Skipped tests

All 61 skips have the same cause: `discord.py not installed`. The `bot/tests/test_discord.py` cases
are guarded by `@unittest.skipIf(discord is None, "discord.py not installed")`. REPO.md `## Tooling
gaps` names `discord.py` (bot/requirements.txt) as absent in a fresh sandbox and states that CI
installs it, so this is a permitted, stated skip. The skipped classes are BootDriveTest (4),
DiscordTest (17), DriveHookTest (2), ProxyTest (4), RequestLoopTest (33), SlashTest (6), and
StartupTest (1), plus DeferredDriveTest (1). Counted: 61 lines with this reason, 0 with any other.

## Working tree

`git status --porcelain` in the scratch after the run: empty (clean).

## Environment

- The repo declares no runtime version: no `engines` in package.json, no `.nvmrc`, `.node-version`,
  `.python-version`, `.tool-versions`, or `go.mod` at the checkout root. `commands.shellSetup` is empty.
- Installed: Python 3.12.3. Nothing declared, so no mismatch.
- `environment: ok`

## Failures

None.

## Verdict

verdict: PASS
sha: 9aa49f755bd05db0f76648091385a349e2a36729
environment: ok
