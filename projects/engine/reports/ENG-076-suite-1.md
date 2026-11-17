# ENG-076 suite run 1

Verdict: PASS

- Branch: eng-076-prose-only-bug-pointer
- Tip SHA: 7c156a7ed0efd8d8daff155209f8401ead6b7714
- Scratch checkout: suite-ENG-076 (removed after this report)
- Command: `commands.unit` exactly: `python3 -m unittest discover -s bot/tests`, run through run.sh
- Log: /tmp/suite-ENG-076/suite-ENG-076.unit.log
- Summary line: `Ran 74 tests in 1.046s` / `OK (skipped=21)`
- Exit code: 0
- Skips: 21, all in bot/tests/test_discord.py, gated by `skipIf(discord is None, "discord.py not installed")`. Known local gap in REPO.md (Tooling gaps); CI installs discord.py and runs them.
- commands.acceptanceSetup: empty, not run. commands.codegen: empty, not run.
- Post-run `git status --porcelain`: clean.

Environment:
- Python 3.12.3 installed. CI declares 3.12 (.github/workflows/ci.yml `python-version: "3.12"`). Match.
- No .nvmrc, .node-version, .python-version, .tool-versions, package.json, or go.mod in the repo.
- Node v24.22.2 is present but the repo declares no Node version.
- discord.py not installed. Install for a local full run: `python3 -m pip install -r bot/requirements.txt` in a venv (the sandbox lacks python3-venv).

Failures: none.
