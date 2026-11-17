# ENG-077 suite-1: unit suite

Branch: eng-077-next-report-agent-name
SHA: 2df98c42d1b739b97592f5e0193ed76af2b205c6
Command: `python3 -m unittest discover -s bot/tests` (REPO.md commands.unit, run verbatim)
Scratch checkout: suite-ENG-077 (removed after this report)
Log: /tmp/suite-ENG-077/suite-ENG-077.unit.log

## PASS

Summary line: `Ran 74 tests in 1.014s` / `OK (skipped=21)`

- 53 passed, 21 skipped. All 21 skips are `discord.py not installed` (bot/requirements.txt pins discord.py==2.4.0, not present in this sandbox). REPO.md documents this as a local-only skip; CI installs discord.py and runs them. These 21 tests were not exercised by this run, so the verdict covers the non-discord tests only.
- `commands.codegen` is empty; no codegen step ran.
- `commands.acceptanceSetup` is empty; none needed.
- `git status --porcelain` after the run: clean (no output).

## FAIL

None.

## BLOCKER

None.

## Environment

- Runtime: Python 3.12.3 installed. No `engines`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod` in the repo, so there is no declared version to compare against. `commands.shellSetup` is empty.
- Missing dependency: discord.py 2.4.0 (bot/requirements.txt). Install command for a local run: `python3 -m venv <dir> && <dir>/bin/pip install -r bot/requirements.txt` (the sandbox lacks python3-venv, per REPO.md Tooling gaps). Classified environmental; the 21 skipped tests need this to run locally.
