# CI-parity suite: batch ENG-137-ENG-137 (suite-2)

Verdict: **PASS** (unit suite, with 37 discord-dependent tests skipped as documented in REPO.md)

- Branch: eng-137-drive-pass-babysit-ci-wait-foreground
- Tip SHA: 31b808e5c06064ea71af4d5a3071c98fd1fa75c1
- Base: main
- Scratch: suite-ENG-137-ENG-137 (created at the tip SHA, removed after this report)
- Files changed vs origin/main: CHANGELOG.md, commands/manage.md, commands/upgrade.md (no bot/, scripts/, or tests/ paths)

## Commands run

- `commands.shellSetup`: empty, no setup run.
- `commands.acceptanceSetup`: empty, not run.
- `commands.codegen`: empty, not run.
- `commands.unit`: `python3 -m unittest discover -s bot/tests`, run through `run.sh` in the scratch checkout.
  - Output: `Ran 114 tests in 6.667s`, `OK (skipped=37)`, exit 0.
  - Log: /tmp/suite-ENG-137-ENG-137/suite-ENG-137-ENG-137.unit.log
- `git status --porcelain` after the run: empty (clean tree; no codegen step, so no codegen diff check).

## Failures

None.

## Environment

- Runtime: no `package.json`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod` in the repo. The CI workflow pins Python 3.12 (`.github/workflows/ci.yml`); installed is Python 3.12.3. No mismatch.
- Skipped tests (37): `discord.py` is not installed in this sandbox (`ModuleNotFoundError: No module named 'discord'`). Install per CI: `python3 -m pip install -r bot/requirements.txt` (sandbox lacks python3-venv, so a venv install was not attempted). This is the documented tooling gap in REPO.md. The skipped discord tests cover `bot/` code that this batch does not touch, so the verdict is not weakened for this diff. CI will run them.
- Process hygiene: a first unit run wrote its log under `worktrees/` by mistake. That file was removed and the run was repeated with the log in /tmp. No other stray files.

## Out-of-scope findings

None.
