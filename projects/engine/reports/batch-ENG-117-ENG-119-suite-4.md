# Suite report: batch ENG-117 to ENG-119 (suite-4)

## Verdict: PASS (with environmental skips)

- Command run: `python3 -m unittest discover -s bot/tests` (commands.unit, exact), run through `scripts/run.sh`.
- Summary line: `Ran 114 tests in 6.551s` / `OK (skipped=37)`, exit 0.
- Branch: `eng-119-respec-route-docs-item-pointer`, tip `a4bebf14b1c9d3ac310c298a8398928d10c52f7d` (base `main`).
- Scratch checkout: `suite-ENG-119` at the tip SHA.
- Log: `/tmp/suite-ENG-119/suite-ENG-119.unit.log` (outside the scratch checkout; `TMPDIR` was unset).
- `git status --porcelain` after the run: clean (no dirty tree).
- commands.acceptanceSetup: empty, not run. commands.codegen: empty, not run. commands.build and commands.lint were not run, since commands.unit is set.

## Failures

None.

## Skips (environmental)

37 tests skipped. The cause is `discord.py` missing in the sandbox (`ModuleNotFoundError: No module named 'discord'`), which REPO.md "Tooling gaps" documents. CI installs it from `bot/requirements.txt`, so the bot tests run there. Classification: environmental. These tests were not exercised locally, so CI is the authority for them.

## Environment

- Python 3.12.3 installed. No runtime version is declared: there is no `engines` in a `package.json`, and no `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod` in the checkout. No mismatch to report. `commands.shellSetup` is empty.
- Missing optional dependency: `discord.py`. Install command for local runs: `python3 -m venv <dir> && <dir>/bin/pip install -r bot/requirements.txt` (the sandbox lacks `python3-venv`, so this may need a system package first).
