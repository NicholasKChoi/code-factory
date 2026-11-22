# ENG-122 suite run 8: PASS (with environmental skips)

- Branch: eng-122-drive-pass-foreground-agents
- Tip SHA: cd22be8d415215c91c66d63e459b38d6a465b9fe
- Scratch checkout: suite-ENG-122 (removed after this report)
- Command: `python3 -m unittest discover -s bot/tests` (commands.unit, run through run.sh)
- Summary line: `Ran 114 tests in 6.583s` / `OK (skipped=37)`, exit 0
- Log: /tmp/suite-ENG-122/suite-ENG-122.unit.log
- commands.acceptanceSetup: empty, not run. commands.codegen: empty, not run.
- Post-run `git status --porcelain`: clean.

## Failures

None. 77 tests ran and passed.

## Skipped tests (environmental)

- 37 tests skipped with `discord.py not installed`. They are the bot tests that import discord.
- Cause: this host has no pip (`/usr/bin/python3: No module named pip`) and no `python3-venv`, so `bot/requirements.txt` (`discord.py==2.4.0`) could not be installed into the scratch.
- These tests did not execute in this run. CI installs the requirement and runs them, so CI is the verdict for them. Rerun this suite there, or on a host with discord.py 2.4.0 installed, before merge.

## Environment

- No runtime version is declared in the repo (no `engines`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod`). `commands.shellSetup` is empty.
- Installed: Python 3.12.3. Declared: none. No mismatch to report.
- Install command for the skipped tests: `python3 -m pip install -r bot/requirements.txt` (discord.py==2.4.0).
