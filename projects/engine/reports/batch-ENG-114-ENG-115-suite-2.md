# batch-ENG-114-ENG-115 suite-2: CI-parity suite gate

Two independent standalone branches, base main. Each tip run in the scratch checkout `suite-ENG-114-ENG-115`, created and removed in turn.

Command: `python3 -m unittest discover -s bot/tests` (REPO.md `commands.unit`), run through `scripts/run.sh`.
`commands.acceptanceSetup` empty, not needed. `commands.codegen` empty, skipped. `commands.unit` set, so build and lint were not run.

## eng-114-run-state-dir-empty-xdg @ 67fcc19e3eb43a5ef5c669f5b6da2e4b6e207c1c

- **PASS**: `Ran 112 tests in 6.362s`, `OK (skipped=37)`, exit 0.
- Log: `/tmp/suite-ENG-114-ENG-115/suite-ENG-114-ENG-115.eng-114.unit.log`
- Post-run `git status --porcelain`: clean.
- Skips are environmental (see Environment). All 37 are `discord.py not installed` in `test_discord.py`.

## eng-115-board-cli-oserror @ 852e30ffb5ef3348160a8a832e3ee53de043a498

- **PASS**: `Ran 113 tests in 6.378s`, `OK (skipped=37)`, exit 0.
- Log: `/tmp/suite-ENG-114-ENG-115/suite-ENG-114-ENG-115.eng-115.unit.log`
- Post-run `git status --porcelain`: clean.
- Skips are the same 37 `discord.py not installed` skips.

## Failures

None on either branch. No failure classification needed.

## Environment

- No runtime version is declared in the repo: no `engines`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod`. `REPO.md` `commands.shellSetup` is empty. Installed: Python 3.12.3. Nothing to compare.
- `discord.py` is not installed in this sandbox (`ModuleNotFoundError: No module named 'discord'`). The 37 `test_discord.py` cases skip, so the bot's Discord tests did not run here on either tip. This is the known gap in REPO.md "Tooling gaps"; CI installs `bot/requirements.txt` and runs them. Install command: `pip install -r bot/requirements.txt` in a venv (the sandbox lacks `python3-venv`). Environmental, not a failure. Treat the Discord coverage as unverified by this gate.
- `shellcheck` is present at `/usr/bin/shellcheck`. Lint was not part of this run.

## Cleanup

Both scratch checkouts removed with `checkout.sh remove`, exit 0. Logs are outside the checkout, under `/tmp/suite-ENG-114-ENG-115/`. No processes started.
