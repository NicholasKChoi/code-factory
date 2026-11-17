# Suite report: batch ENG-078-ENG-078 (suite-2)

Verdict: PASS

- Branch: eng-078-auto-pull-main
- Tip SHA: b987219083482cec64eedc534fcfa2421abfa818 (verified in the scratch checkout)
- Scratch checkout: suite-ENG-078-ENG-078, created by checkout.sh scratch
- Command run: `commands.unit` = `python3 -m unittest discover -s bot/tests`, run through run.sh in the scratch checkout
- Log: /tmp/suite-ENG-078-ENG-078/suite-ENG-078-ENG-078.unit.log
- Summary line: `Ran 74 tests in 0.993s` / `OK (skipped=21)` (exit 0)
- Post-run `git status --porcelain`: clean (no codegen configured, no dirty tree)

Skipped tests: all 21 are in `bot/tests/test_discord.py` and skip with `discord.py not installed`
(`ModuleNotFoundError: No module named 'discord'` in this sandbox). This is the known tooling gap in REPO.md
(CI installs `bot/requirements.txt`). Classified environmental; these tests were not exercised by this run.

Not run: `commands.acceptance` (not part of the unit verdict; only acceptance-test runs it). `commands.build`
and `commands.lint` not run because `commands.unit` is set.

## Environment

- Runtime: Python 3.12.3 (system `python3`). The repo declares no runtime version file (no `package.json`,
  `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod`), so there is no version
  mismatch to report.
- `commands.shellSetup`, `commands.acceptanceSetup`, and `commands.codegen` are all empty; none were run.
- Missing optional dependency: `discord.py`. Install for CI parity: `pip install -r bot/requirements.txt`
  (in a venv; the sandbox lacks `python3-venv`).

## Failures

None.

## Cleanup

Scratch checkout removal is run after this report is written; see the manager-facing summary for the
result.
