# Suite report: batch ENG-165-ENG-165 (suite-1)

Verdict: PASS (with 36 environmental skips)

- Branch: eng-165-chore-type-mismatch
- Tip SHA: 7ccb92aac4cf6b9996c75d4e5c40271d64086ce8
- Base: main
- Scratch: suite-ENG-165-ENG-165 (removed after this report)

## Command run

`commands.unit` run exactly as configured, through run.sh:

    python3 -m unittest discover -s bot/tests

Log: /tmp/suite-ENG-165-ENG-165/suite-ENG-165-ENG-165.unit.log

Summary line: `Ran 113 tests in 8.633s` / `OK (skipped=36)`. Exit 0.

## Skips (environmental)

All 36 skips are in bot/tests/test_discord.py and read `discord.py not installed`. The sandbox has no
discord.py (`ModuleNotFoundError: No module named 'discord'`). REPO.md `## Tooling gaps` documents this,
and CI installs bot/requirements.txt so those tests run there. Not run locally, so the discord bot
tests are unverified here.

## Steps not run

- commands.shellSetup: empty, nothing loaded.
- commands.acceptanceSetup: empty, not run.
- commands.codegen: empty, not run. Tree-dirty check therefore covers only the unit run.
- commands.acceptance: not in the requested suite (unit only), not run.

## Working tree

`git status --porcelain` after the run: empty (clean).

## Environment

- Declared runtime: none found (no `engines`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod`).
- Installed: Python 3.12.3. No mismatch to report.
- Missing optional dependency: discord.py (see Skips). Install command: `pip install -r bot/requirements.txt` in a venv (the sandbox lacks python3-venv).

## Failures

None.
