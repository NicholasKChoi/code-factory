# Suite report: batch ENG-275, ENG-306 (M7)

## Run

- Scratch: `checkout.sh scratch` at `360f93fb59fc3bc0fdc097535f2b3a99c22d67d9` (name `suite-ENG-275-ENG-306`), listed branch `eng-306-port-retro-gather`. Exit 0. HEAD confirmed as the named SHA.
- Command: `commands.unit` = `python3 -m unittest discover -s bot/tests`, run through `run.sh` in the scratch. Full output teed to `/tmp/cf-scratchpad/suite-ENG-275-ENG-306/unit.log`.
- `commands.codegen` empty, `commands.acceptanceSetup` empty, `commands.shellSetup` empty. No codegen or setup step ran.
- Summary line: `Ran 163 tests in 7.114s` / `OK (skipped=66)`.
- `git status --porcelain` after the run: empty (clean tree).
- Lint, build, and acceptance were not part of this suite (`commands.unit` is set, so the fallback did not apply).

## Lineage note

The batch's ENG-275 tip recorded in TASK-GRAPH.md (`196bb49fa73c1f2073d4bd3c99bacff43490a79e`) is not an ancestor of `360f93f`. It is not present in the local code repo either. The named SHA is ENG-306's stack on `main` (`94d6a4c` retro-gather port, `360f93f` docs). This run therefore does not exercise ENG-275's commits. The manager should confirm whether ENG-275 belongs in this batch's suite and, if so, which SHA covers it.

## Skipped tests (66)

All 66 skips are in `test_discord.py` (bot/tests), with the cause `discord.py not installed`. `REPO.md` `## Tooling gaps` names `discord.py` as unavailable in a fresh sandbox and states that the discord bot tests skip without it, so this is a permitted, stated cause and the verdict stays PASS. CI installs `discord.py` and runs these tests.

Skipped classes and counts (verbose run, `unit-verbose.log` in the same scratchpad dir):
- `test_discord.RequestLoopTest`: 29
- `test_discord.DiscordTest`: 15
- `test_discord.SlashTest`: 6
- `test_discord.BootDriveTest`: 4
- `test_discord.ProxyTest`: 4
- `test_discord.PluginCmdTest`: 3
- `test_discord.DriveHookTest`: 2
- `test_discord.StartupTest`: 2
- `DeferredDriveTest` (bot-to-loop chain): 1

The full per-test list is in `/tmp/cf-scratchpad/suite-ENG-275-ENG-306/unit-verbose.log`.

## Environment

- Runtime: Python 3.12.3 (through `run.sh`). The repo declares no runtime version (no `engines`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod`). Environment: ok.

## Failures

None.

## Verdict

verdict: PASS
sha: 360f93fb59fc3bc0fdc097535f2b3a99c22d67d9
environment: ok
