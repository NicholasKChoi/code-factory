# Suite report: batch ENG-201-ENG-201 (ENG-201)

## PASS

- Command run: `python3 -m unittest discover -s bot/tests` (`commands.unit`), run through `scripts/run.sh`, output teed to `<scratchpad>/suite-ENG-201-ENG-201/unit.log`.
- Summary line: `Ran 113 tests in 6.731s` / `OK (skipped=36)`, exit 0.
- Branch SHA: `9c16c546fde7cc3d3d86fde7fbdf47dd3108c65a` (top branch `eng-201-run-pass-lint-graph`).
- Skips: all 36 are `discord.py not installed`. `discord.py` (bot/requirements.txt) is absent in this sandbox, which REPO.md "Tooling gaps" documents; CI installs it, so those tests did not run here. Not counted as failures.
- `commands.acceptanceSetup` and `commands.codegen` are empty in REPO.md; neither ran. `commands.acceptance` was not in scope for this run.
- Tree after the run: `git status --porcelain` empty, so no dirty-tree failure.
- Scratch checkout `suite-ENG-201-ENG-201` removed cleanly.

## Environment

- No runtime version file declares a version in the checkout (no `package.json`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod`). `.github/workflows/ci.yml` pins Python 3.12. Local `python3` is 3.12.3, which matches.
- `commands.shellSetup` is empty, so run.sh loaded nothing extra.
- Status: `environment: ok`.
- Missing local tool: `discord.py` 2.4.0. Install command for a local run: `python3 -m pip install -r bot/requirements.txt` (sandbox lacks python3-venv, so a venv is not an option here). Its absence is the only reason for the 36 skips.

## Verdict block

## Verdict
verdict: PASS
sha: 9c16c546fde7cc3d3d86fde7fbdf47dd3108c65a
environment: ok
