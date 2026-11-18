# Suite gate: batch ENG-088-ENG-088

Verdict: PASS (commands.unit, full run, 83 tests, OK, 21 skipped for a missing optional dependency)

- Branch: eng-088-simplify-must-run-skill
- Tip SHA: 05d2120ac55b61fd9ba9e63bd401cda55fff1367
- Scratch checkout: suite-ENG-088-ENG-088 (created at the tip SHA, removed after this report)
- Log: /tmp/suite-ENG-088-ENG-088/suite-ENG-088-ENG-088.unit.log

## Command run

`python3 -m unittest discover -s bot/tests` (commands.unit), run through `run.sh`, output teed to the log above.

Summary line: `Ran 83 tests in 2.544s` / `OK (skipped=21)`, exit 0.

## Skips

All 21 skips are in bot/tests/test_discord.py (DiscordTest and BootDriveTest), reason `discord.py not installed`
(`ModuleNotFoundError: No module named 'discord'` under run.sh). This is the known tooling gap in REPO.md
("Tooling gaps"), classified environmental. The batch does not touch `bot/**`
(files changed against origin/main: CHANGELOG.md, commands/init.md, commands/manage.md, commands/upgrade.md,
scripts/allow.sh, scripts/simplify-proof.sh, tests/acceptance/test_manage_next_calls.py,
tests/acceptance/test_simplify_proof.py), so the skipped tests are not covering this diff. CI installs discord.py and runs them.

## Steps

- commands.shellSetup: empty. Runtime checked as `python3 --version` through run.sh: Python 3.12.3 at /usr/bin/python3.
- commands.acceptanceSetup: empty, not run.
- commands.codegen: empty, not run. Post-run tree check therefore covers the unit run only.
- commands.build and commands.lint: not run (commands.unit is set).
- commands.acceptance: not run. Per common.md it belongs to acceptance-test, not suite. The batch changes
  tests/acceptance/test_manage_next_calls.py and tests/acceptance/test_simplify_proof.py, so the acceptance
  run is still owed by acceptance-test.
- `git status --porcelain` after the run: clean (no output).

## Environment

- Runtime: Python 3.12.3. No `.python-version`, `.tool-versions`, `.nvmrc`, `.node-version`, `engines`, or `go.mod`
  in the repo, so no declared version to compare against. No mismatch to report.
- Missing dependency: discord.py (bot/requirements.txt) is not installed in this sandbox. Install in a venv
  with `pip install -r bot/requirements.txt` to run the 21 skipped bot tests locally. The sandbox lacks
  `python3-venv`, so this could not be verified here.

## Failures

None.
