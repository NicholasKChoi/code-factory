# ENG-136 suite gate (suite-8)

Verdict: PASS (with a coverage caveat: 36 bot tests skipped, see Environment)

- Branch: eng-136-remove-bot-discovery-loop
- Tip SHA: 1428e6ba2d192ef2cd1fde6b22779a6907193601
- Base: main
- Scratch checkout: suite-ENG-136 (created via checkout.sh scratch, removed after this report)

## Commands

- commands.shellSetup: empty, nothing sourced
- commands.acceptanceSetup: empty, not run
- commands.codegen: empty, not run
- commands.unit: `python3 -m unittest discover -s bot/tests`, run in the scratch checkout
  - Log: `${TMPDIR:-/tmp}/suite-ENG-136/suite-ENG-136.unit.log`
  - Summary: `Ran 113 tests in 6.544s` / `OK (skipped=36)`, exit 0
- Post-run `git status --porcelain`: empty (clean tree)

## Failures

None.

## Skipped tests (environmental)

36 tests skipped with reason `discord.py not installed`. This is the known tooling gap in REPO.md
(bot/requirements.txt not installed in this sandbox; CI installs it). These bot tests did not execute
in this gate, so the pass covers the 77 non-skipped tests only. Classification: environmental.

## Environment

- No runtime version is declared in the repo: no `engines` in package.json, no .nvmrc, .node-version,
  .python-version, .tool-versions, or go.mod. Nothing to compare against.
- Installed: Python 3.12.3 (system python3). No mismatch check possible.
- Missing module: discord.py. Install command (per bot/requirements.txt): `pip install -r bot/requirements.txt`
  in a venv (python3-venv is absent in this sandbox per REPO.md, so this needs the owner's environment).
