# Suite report: batch ENG-260-ENG-260

Scratch checkout: `suite-ENG-260-ENG-260` at `82a4b1c24e858ded25050105dd20cf221164cf2e` (top branch `eng-260-checks-evidence-head-length`, base `main`).
Command: `commands.unit` = `python3 -m unittest discover -s bot/tests`, run through `run.sh` with no setup, no codegen, no acceptanceSetup (all empty in REPO.md).
Log: `/tmp/suite-ENG-260-ENG-260-scratch/suite-ENG-260-ENG-260/unit.log`

## Result

`Ran 160 tests in 7.109s` / `OK (skipped=63)`, exit 0.

## Skipped tests

All 63 skips are in `test_discord` (the bot's discord tests), each with the reason `discord.py not installed`. REPO.md `## Tooling gaps` names `discord.py` (bot/requirements.txt) as unavailable in the factory environment and states the condition (CI installs it), so this is a permitted skip and the verdict stays PASS. Counted by name: `test_discord` skipped 63 of 63; no other skip reasons appear.

## Codegen and tree state

No codegen configured. `git status --porcelain` after the run is empty; the tree is clean.

## Environment

The repo declares no runtime version (no `engines`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod` in the scratch checkout), so there is nothing to mismatch. `commands.shellSetup` is empty. environment: ok.

## Not run

`commands.acceptance` and `commands.lint` were not part of this suite's scope (the unit command is the verdict). No failures to classify.

## Verdict
verdict: PASS
sha: 82a4b1c24e858ded25050105dd20cf221164cf2e
environment: ok
