# CI-parity suite: batch ENG-059-ENG-059

Verdict: **PASS**

- Branch: eng-059-bot-start-drive-at-boot
- Top-of-stack SHA: d03bfc0ba35a922dfa5b9cd79c47f0a44f3eb1d9
- Scratch checkout: suite-ENG-059-ENG-059 (created at d03bfc0, removed cleanly)

## Unit (commands.unit)

Command: `python3 -m unittest discover -s bot/tests`
Log: `${TMPDIR:-/tmp}/suite-ENG-059-ENG-059/suite-ENG-059-ENG-059.unit.log`
Summary: `Ran 74 tests in 1.002s` / `OK (skipped=21)`

The 21 skips are the discord.py tests. REPO.md "Tooling gaps" documents discord.py as absent in a fresh sandbox, so this is environmental, not a failure.

## Acceptance (commands.acceptance)

Command: `python3 -m unittest discover -s tests/acceptance`
Log: `${TMPDIR:-/tmp}/suite-ENG-059-ENG-059/suite-ENG-059-ENG-059.acceptance.log`
Summary: `Ran 294 tests in 100.613s` / `OK`

The log contains many ResourceWarning lines (unclosed files in test_checks_evidence.py and the fixture). They are warnings, not failures, and do not change the verdict.

## Tree and setup

- commands.shellSetup, acceptanceSetup, codegen: all empty, so none run.
- `git status --porcelain` after the runs: clean.
- No runtime manifest (package.json, .nvmrc, .node-version, .python-version, .tool-versions, go.mod) exists in the repo. Installed runtime: Python 3.12.3. No version mismatch to report.

## Failures

None.

## Environment

- No runtime version mismatch (no declared version; Python 3.12.3 installed).
- discord.py not installed: 21 unit tests skipped (known gap in REPO.md).
- Logs are kept outside the scratch checkout, so they did not dirty the tree.
