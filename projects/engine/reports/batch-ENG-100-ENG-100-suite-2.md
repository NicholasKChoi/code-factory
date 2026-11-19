# Suite report: batch ENG-100-ENG-100 (branch eng-100-control-py)

Verdict: PASS (unit suite), with 21 environmental skips.

- Base: origin/main. Branch tip (top of stack): a46bb91c55e07d15f87c452c57cf78a25d344a4d
- Scratch checkout: suite-ENG-100-ENG-100 (created at the tip SHA, verified with rev-parse)
- commands.acceptanceSetup: empty, not run. commands.codegen: empty, not run.
- commands.unit: `python3 -m unittest discover -s bot/tests`, run through run.sh.
  - Summary: `Ran 91 tests in 3.967s` / `OK (skipped=21)`, exit 0.
  - Log: /tmp/suite-ENG-100-ENG-100/suite-ENG-100-ENG-100.unit.log
- Full command used for the verdict; no touched-package subset run.
- Skips: all 21 are `discord.py not installed` (REPO.md Tooling gaps: discord.py is absent in a fresh sandbox; CI installs it). Classified environmental.
- git status --porcelain after the run: clean (no output). No codegen run, so no codegen drift check.

## Failures

None.

## Environment

- Runtime version check: the repo declares no runtime version (no `engines` in package.json, no .nvmrc, .node-version, .python-version, .tool-versions, or go.mod at the repo root). No mismatch to report.
- commands.shellSetup is empty; run.sh used the default shell environment.
- discord.py is not installed in this sandbox, so the bot tests skip (21 of 91). Install for a full local run: `pip install -r bot/requirements.txt` in a venv (the sandbox lacks python3-venv, per REPO.md). CI installs it and runs these tests.
- shellcheck: not part of commands.unit; not run here.

## Scratch cleanup

Remove is run after this report is written: `checkout.sh remove <PROJECT_DIR> suite-ENG-100-ENG-100`.
