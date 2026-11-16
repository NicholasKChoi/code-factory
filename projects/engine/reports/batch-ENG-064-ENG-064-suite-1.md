# Suite report: batch ENG-064-ENG-064 (suite-1)

Verdict: **PASS**

- Branch: eng-064-ci-install-discord-py
- Tip SHA: 39f89ab86c9f6a0c8667dfe2e8e4072800efce98
- Scratch checkout: suite-ENG-064-ENG-064 (created at the tip SHA, top branch listed)

## Commands

- `commands.acceptanceSetup`: empty, not run.
- `commands.codegen`: empty, not run.
- `commands.unit`: `python3 -m unittest discover -s bot/tests`, run through run.sh.
  - Run 1 (sandbox Python, discord.py absent): `Ran 74 tests`, `OK (skipped=21)`.
  - Run 2 (CI parity, discord.py==2.4.0 from bot/requirements.txt on PYTHONPATH): `Ran 74 tests in 4.031s`, `OK`, 0 skipped.
  - Verdict comes from run 2. Log: /tmp/suite-ENG-064-ENG-064/suite-ENG-064-ENG-064.unit.log. Run 1 output was overwritten by run 2 in that file.
- The traceback in the log (`boot drive start failed ... OSError: boom`) comes from a deliberate fault in bot/tests/test_discord.py `flaky` and is logged, not a failure.
- `git status --porcelain` after the run: clean (no output).

## Environment

- Runtime: no `engines`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod` in the repo. Python 3.12.3 installed; no declared version to compare.
- Dependency gap: `pip` is absent from /usr/bin/python3, and `python3-venv` is missing. discord.py was installed with `uv pip install --python /usr/bin/python3 --target /tmp/suite-ENG-064-ENG-064/pydeps -r bot/requirements.txt` (outside the checkout). Run 2 used `PYTHONPATH=/tmp/suite-ENG-064-ENG-064/pydeps`.
- The 21 skips in run 1 versus the 18 noted in REPO.md "Tooling gaps" reflect the current test count; the skip cause is the missing discord.py, which is the environmental gap the ticket targets.

## Failures

None.

## Cleanup

- Scratch removal: `checkout.sh remove` run after this report was written (result in the final handback).
- Dependency target /tmp/suite-ENG-064-ENG-064 is outside any checkout; left in place.
