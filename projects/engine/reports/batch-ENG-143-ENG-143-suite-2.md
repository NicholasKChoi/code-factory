# Suite report: batch ENG-143-ENG-143

Top-of-stack SHA: 0a9efc9f09297a1d4edfc1526fc91fbd9560a41f (branch eng-143-rebase-open-pr-onto-base)
Scratch checkout: suite-ENG-143-ENG-143 (removed after the run)

## Verdict: PASS

### commands.unit: `python3 -m unittest discover -s bot/tests`
- Summary: `Ran 114 tests in 6.513s`, `OK (skipped=37)`, exit 0
- Log: /tmp/suite-ENG-143-ENG-143/suite-ENG-143-ENG-143.unit.log
- The 37 skips are the discord bot tests: `discord.py` is not installed locally (`ModuleNotFoundError: No module named 'discord'`), which REPO.md documents as a known local gap. CI installs it, so those tests did not run here.

### commands.acceptance: `python3 -m unittest discover -s tests/acceptance`
- REPO.md lists it as part of the suite, so it was run.
- Summary: `Ran 670 tests in 320.125s`, `OK`, exit 0
- Log: /tmp/suite-ENG-143-ENG-143/suite-ENG-143-ENG-143.acceptance.log
- Only ResourceWarnings (unclosed files in test helpers) were printed. They are not failures.

### Other steps
- commands.acceptanceSetup: empty, not run.
- commands.codegen: empty, not run.
- commands.build and commands.lint: not run, since commands.unit is set.
- `git status --porcelain` after both runs: clean (empty). The tree is not dirty.

## Failures
None.

## Environment
- No runtime version is declared in the repo: no `engines` in package.json, no `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod`. So there was no version to check against.
- `commands.shellSetup` is empty. Commands ran through run.sh with no setup step.
- Installed: Python 3.12.3. Nothing declared to compare it with.
- Missing locally: `discord.py` (see the 37 skips above). Install: `pip install -r bot/requirements.txt` in a venv (the sandbox lacks python3-venv, per REPO.md).

## Notes
- Report path: the n-suffix follows the rule. The only existing report with this id is `batch-ENG-143-ENG-143-simplify-1.md`, and this file is suite-2.
