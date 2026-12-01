# Suite report: batch ENG-198 (suite-ENG-198-ENG-198)

## Run

- Branch: eng-198-standalone-behind-conflict-resolve, base main.
- Scratch checkout: `checkout.sh scratch` at 3c635bbd5a9752b6904a40c99ceb7839f1327344 (top branch listed). HEAD matches the named SHA.
- Setup: `commands.shellSetup` empty, `commands.acceptanceSetup` empty, `commands.codegen` empty. No codegen step ran.
- Command: `commands.unit` = `python3 -m unittest discover -s bot/tests`, run through `run.sh` in the scratch. The full command is the verdict source.
- Log: `/tmp/scratchpad-ENG-198.LsKbLn/suite-ENG-198-ENG-198/unit.log` (verbose re-run at `unit-verbose.log` in the same dir).
- `commands.acceptance` was not part of this suite (not in scope for the unit gate).

## Result

- Summary line: `Ran 147 tests in 6.589s` / `OK (skipped=56)`, exit 0.
- Failures: none.
- Tree after the run: `git status --porcelain` is empty. No codegen step, so no codegen dirty-tree check applies.

## Skipped tests

All 56 skips are `discord.py not installed`, in `bot/tests/test_discord.py` (DiscordTest, SlashTest, RequestLoopTest, BootDriveTest, StartupTest, ProxyTest, DriveHookTest). The import check (`import discord`) fails in the scratch's runtime (`ModuleNotFoundError: No module named 'discord'`).

The cause is a permitted, stated skip: REPO.md `## Tooling gaps` names `discord.py` (bot/requirements.txt) as not installed in a fresh sandbox, and the discord bot tests skip without it locally (CI installs it). `commands.shellSetup` is empty and no setup export would provide discord.py, so this is not a missing-setup BLOCKER. The verdict stays PASS. CI runs these tests with discord.py installed and is the place they run for real.

Non-skipped tests (91) include `test_intake.IntakeTest.test_each_kind_has_its_tag_and_a_repeat_is_skipped` (ok).

## Environment

- Declared runtime: none. No `engines`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod` in the repo; the only pin is `.github/workflows/ci.yml` `python-version: "3.12"`.
- Installed: Python 3.12.3 (via run.sh). Matches CI's 3.12.
- Result: `environment: ok`.

## Verdict

verdict: PASS
sha: 3c635bbd5a9752b6904a40c99ceb7839f1327344
environment: ok
