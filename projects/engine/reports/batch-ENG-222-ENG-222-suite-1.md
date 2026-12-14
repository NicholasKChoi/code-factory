# Suite report: batch ENG-222-ENG-222 (task ENG-222, branch eng-222-link-py-urls)

## Run

- Scratch checkout: `suite-ENG-222-ENG-222` at `182373ea89b26a7d645798af5f703715ba1bff08` (the top-of-stack SHA, top branch `eng-222-link-py-urls`, base `main`). Created with `checkout.sh scratch`, exit 0.
- Setup: `commands.shellSetup` and `commands.acceptanceSetup` are empty in REPO.md. `commands.codegen` is empty, so no codegen step ran.
- Unit command (the full command, the verdict source): `python3 -m unittest discover -s bot/tests`, run through `run.sh`. Log: `/tmp/cf-scratchpad/suite-ENG-222-ENG-222/unit.log`.
- Summary line: `Ran 155 tests in 6.813s` / `OK (skipped=61)`. Exit 0.
- A second run of the same command with `discover -v` gave the per-test skip reasons (`/tmp/cf-scratchpad/suite-ENG-222-ENG-222/unit-verbose.log`).
- `commands.acceptance` was not run: the batch is limited to the unit command, and acceptance-test owns that run.
- Post-run `git status --porcelain` in the scratch: empty (clean tree). HEAD is still `182373ea89b26a7d645798af5f703715ba1bff08`.

## Skipped tests

All 61 skips are in `bot/tests/test_discord.py`, with the cause `discord.py not installed`. REPO.md `## Tooling gaps` names `discord.py` (bot/requirements.txt) as not installed in a fresh sandbox and states the skip condition; CI installs it. This is a permitted, stated skip, so the verdict stays PASS. The skipping classes are BootDriveTest, DiscordTest, DriveHookTest, ProxyTest, RequestLoopTest, DeferredDriveTest, SlashTest, and StartupTest.

Note for the owner: the discord bot tests did not execute in this sandbox. They run in CI, where `discord.py` is installed.

## Failures

None.

## Environment

- Declared runtime: no `engines` (no package.json), no `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod` in the checkout. CI (`.github/workflows/ci.yml`) pins Python `3.12`.
- Installed: Python 3.12.3 (checked through `run.sh`). Major and minor match the CI pin.
- Result: `environment: ok`.

## Verdict

verdict: PASS
sha: 182373ea89b26a7d645798af5f703715ba1bff08
environment: ok
