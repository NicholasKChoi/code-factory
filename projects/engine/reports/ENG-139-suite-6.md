# ENG-139 suite gate (suite-ENG-139)

Verdict: PASS (unit suite green; 37 tests skipped for a known local tooling gap, see Environment)

Branch: eng-139-question-bot-stale-messages
Top-of-stack SHA: 882eb46c1640eb1f9c0fcb09d149b900fd9ccab0
Base: main

## Run

- Scratch: `checkout.sh scratch` created `worktrees/suite-ENG-139` at 882eb46c (top branch listed, so the SHA resolved).
- Command: `commands.unit` exactly, `python3 -m unittest discover -s bot/tests`, run through `run.sh`.
- Log: `/tmp/suite-ENG-139/suite-ENG-139.unit.log` (scratchpad env var unset, so `/tmp` used).
- Summary line: `Ran 114 tests in 6.602s` / `OK (skipped=37)`.
- `commands.acceptanceSetup` and `commands.codegen` are empty in REPO.md; neither was run.
- Not run: `commands.acceptance` and `commands.lint`. This gate follows the spec's unit-only step. CI also runs lint and acceptance, so run those separately if the parity check requires them.
- Post-run `git status --porcelain` in the scratch: clean. Scratch HEAD unchanged at 882eb46c.

## Environment

- Declared runtime: none found. No `package.json`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod` in the repo. `commands.shellSetup` is empty.
- Installed: Python 3.12.3 (via run.sh).
- Skipped tests: 37, all in the discord bot tests. `discord.py` is not installed locally (`ModuleNotFoundError: No module named 'discord'`). This is the known gap in REPO.md "Tooling gaps". CI installs `bot/requirements.txt`, so these 37 tests run there and were not exercised here. Install command: `pip install -r bot/requirements.txt` in a venv (the sandbox lacks python3-venv).

## Failures

None.

## Cleanup

Scratch `suite-ENG-139` removed with `checkout.sh remove` (exit 0).
