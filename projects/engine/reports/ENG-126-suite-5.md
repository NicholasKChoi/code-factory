# ENG-126 suite-5: unit suite

Verdict: PASS (with 37 skipped tests, environmental)

- Branch: eng-126-ticket-existing-tests-set-members
- Tip SHA: 998f2d6464f85f5c97b3482dc58421078e1a386e
- Scratch checkout: suite-ENG-126 (removed after this report)
- Command: `python3 -m unittest discover -s bot/tests` (commands.unit, run through run.sh)
- Log: /tmp/suite-ENG-126/suite-ENG-126.unit.log
- Summary line: `Ran 114 tests in 6.567s` / `OK (skipped=37)`, exit 0

## Steps

- commands.acceptanceSetup: empty, not run.
- commands.codegen: empty, not run.
- commands.build and commands.lint: not run (commands.unit is set).
- `git status --porcelain` after the run: clean, no output.

## Skipped tests (environmental)

All 37 skips read `discord.py not installed`. The discord bot tests need `bot/requirements.txt`, which this sandbox does not have. REPO.md lists this as a known tooling gap, and CI installs discord.py, so these tests run there. Any change to discord-dependent bot code is not covered by this local verdict. CI is the check for them.

## Environment

- No runtime version is declared in the scratch checkout: no `package.json`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod`. No mismatch to report.
- Python 3.12.3 is installed (checked through run.sh, shellSetup empty).
- Missing optional dependency: discord.py (see above).
