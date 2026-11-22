# CI-parity suite: batch ENG-142-ENG-142

Verdict: PASS

- Branch: eng-142-allow-coverage-every-call-on-a-line
- Top-of-stack SHA: 6f104fdc443d63ab1e3f0b487da6006f7410e9ac
- Base: main
- Scratch checkout: suite-ENG-142-ENG-142 (created at the SHA, clean after the run)

## Command run

`commands.unit` exactly, through run.sh:
`python3 -m unittest discover -s bot/tests`

Log: /tmp/suite-batch-ENG-142-ENG-142/suite-batch-ENG-142-ENG-142.unit.log

Summary line: `Ran 114 tests in 6.585s` / `OK (skipped=37)`, exit 0.

Skips: 37 tests skip in `bot/tests/test_intake.py`, `test_board.py`, and `test_discord.py` because `discord.py` is not installed in this sandbox (`ModuleNotFoundError: No module named 'discord'`). This is the known tooling gap in REPO.md; CI installs `bot/requirements.txt`, so those tests run there. Classified environmental, not a failure. The CI run is the authority for those 37 tests.

Not run: `commands.acceptanceSetup` and `commands.codegen` are empty in REPO.md, so neither ran. `commands.acceptance` is not part of the unit verdict and was not run here (the acceptance step in CI is separate).

## Tree state

`git status --porcelain --untracked-files=all` after the unit run: empty. No codegen dirty-tree check applies (codegen is unset).

## Environment

- Python 3.12.3 installed; CI pins `python-version: "3.12"` (`.github/workflows/ci.yml`). Match.
- No `package.json`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod` in the repo. No other runtime version to check.
- `discord.py` missing locally (see skips above). Install for a local full run: `python3 -m pip install -r bot/requirements.txt` in a venv (the sandbox lacks `python3-venv`).

## Failures

None.

## Cleanup

Scratch removal: `checkout.sh remove "$PROJECT_DIR" suite-ENG-142-ENG-142` (see the handback for the result).
