# CI-parity suite: four standalone branches (ENG-084, ENG-087, ENG-089, ENG-086)

Commands (REPO.md): `commands.unit` = `python3 -m unittest discover -s bot/tests`; `commands.lint` = the repo lint command (bash -n, py_compile, shellcheck -S warning). `commands.acceptanceSetup`, `commands.codegen`, `commands.shellSetup` are empty, so none ran. Each branch ran in a fresh scratch checkout at its tip (suite-ENG-084-ENG-086, reused, removed at the end). Logs: /tmp/suite-ENG-084-ENG-086/eng-<nnn>.unit.log and eng-<nnn>.lint.log.

## eng-084-designer-target-occupants: PASS
- Tip: 5379a2f65ea0e31ee3b563f1c8db0cc877e660c2
- unit: `Ran 83 tests ... OK (skipped=21)`, exit 0
- lint: exit 0, no output
- git status --porcelain after run: clean

## eng-087-implementer-runs-own-acceptance-specs: PASS
- Tip: be232d7104589c1a286dc41bc797352baf8752f8
- unit: `Ran 83 tests ... OK (skipped=21)`, exit 0
- lint: exit 0, no output
- git status: clean

## eng-089-tech-lead-reachability-check: PASS
- Tip: 369b56160cc0edd815ef9327642ffc03eff91428
- unit: `Ran 83 tests ... OK (skipped=21)`, exit 0
- lint: exit 0, no output
- git status: clean

## eng-086-stale-body-path-by-script: PASS
- Tip: a0d25b2b5712f7ce0e46eb53d4a220bc06fc92dd
- unit: `Ran 83 tests ... OK (skipped=21)`, exit 0
- lint: exit 0, no output
- git status: clean

## Caveats
- 21 unit tests skip on every branch because `discord.py` is not installed in this sandbox (`ModuleNotFoundError: No module named 'discord'`), so the bot tests that need it did not run here. CI installs `bot/requirements.txt`, so the CI verdict may differ on those 21. Identical counts across all four branches suggest none of the four touches the skipped bot tests, but this was not verified.
- Lint ran with shellcheck present (/usr/bin/shellcheck), so the shellcheck step was not skipped.

## Environment
- Python 3.12.3. No `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, `go.mod`, or `engines` file is declared, so no runtime mismatch.
- git 2.43.0 (sandbox). Runner git is newer; no effect seen here.
- `commands.shellSetup` is empty, so run.sh was not needed.

## Working tree
- Scratch checkout removed via `checkout.sh remove` (exit 0).
