# Suite report: ENG-202 (single branch, scratch suite-ENG-202)

Branch: eng-202-migration-check-rejects-000 (standalone, based on origin/main)
SHA run: 27c7e9383fd7a10f5fada1c0aa7f5e1ebc4121ba

## Commands

- Scratch: `checkout.sh scratch <PROJECT_DIR> suite-ENG-202 27c7e9383fd7a10f5fada1c0aa7f5e1ebc4121ba eng-202-migration-check-rejects-000`, created at the SHA.
- `commands.shellSetup`: empty. `commands.codegen`: empty, so no codegen step and no codegen dirty-tree check.
- `commands.acceptanceSetup`: empty, so the unit run has no setup prefix.
- `commands.unit`: `python3 -m unittest discover -s bot/tests`, run through run.sh. Log: `/tmp/cf-scratch/suite-ENG-202/unit.log`.
- Verbose re-run (same command, `discover -v`) for the skip list: `/tmp/cf-scratch/suite-ENG-202/unit-v.log`.
- `git status --porcelain` after the run: empty (clean tree).

## Results

Summary line: `Ran 147 tests in 6.697s` / `OK (skipped=56)`, exit 0.

Skipped tests: 56, all with the cause `discord.py not installed`.
- 55 in `test_discord` (bot/tests/test_discord.py), including `BootDriveTest.*`.
- 1 in `DeferredDriveTest`.

The skip cause is the permitted one: REPO.md `## Tooling gaps` names `discord.py` (bot/requirements.txt) as not installed in a fresh sandbox, and CI installs it. These skips are listed here and do not turn the verdict into BLOCKER. Those 56 tests did not run in this environment, so the discord bot paths touched by the ticket were not exercised here.

## Environment

- No runtime version is declared in the repo (no `engines`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod`). Installed: Python 3.12.3. Nothing to compare, so no mismatch.

## Failures

None.

## Verdict

verdict: PASS
sha: 27c7e9383fd7a10f5fada1c0aa7f5e1ebc4121ba
environment: ok
