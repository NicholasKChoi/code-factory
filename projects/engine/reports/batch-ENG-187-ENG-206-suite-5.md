# Suite report: ENG-206 (single branch eng-206-ci-node24-actions)

Scratch checkout: `suite-ENG-206` at `f6b17d4d57d0f94cff3d0df3c48271f8fa599b8f` (branch `eng-206-ci-node24-actions`, based on origin/main). Diff vs origin/main touches only `.github/workflows/ci.yml` (actions/checkout v4 to v7, actions/setup-python v5 to v7).

## Environment

- Declared runtime: no `package.json`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod`. The CI workflow pins `python-version: "3.12"` in `.github/workflows/ci.yml`. Installed: Python 3.12.3. Match, so `environment: ok`.
- `commands.shellSetup` is empty, so run.sh loaded nothing.
- `commands.unit` ran with the bot dependencies installed. The first run had no discord.py and skipped 56 tests (`bot/tests/test_discord.py`, `skipIf(discord is None, "discord.py not installed")`). That skip was caused by a missing install step (CI runs `pip install -r bot/requirements.txt` before its unit step), not by the diff. I did not count it as a pass. I installed `discord.py==2.4.0` and its requirements from `bot/requirements.txt` with uv into a venv under the scratchpad (`/tmp/suite-scratch.QseWQz/venv`). The system Python has no pip, and `python3 -m venv` lacks ensurepip. The unit command was then run with that venv first on PATH.
- `commands.codegen` and `commands.acceptanceSetup` are empty, so no codegen or setup step ran.

## Run

1. `commands.unit` ("python3 -m unittest discover -s bot/tests") via run.sh in the scratch, with the venv on PATH. Log: `/tmp/suite-scratch.QseWQz/suite-ENG-206/unit.log`.
   - Summary: `Ran 147 tests in 22.724s` / `OK`. Exit 0.
   - Skipped: none (0 skip lines in the log).
2. `git status --porcelain` in the scratch after the run: empty (clean tree).
3. The first run without discord.py (log `/tmp/suite-scratch.QseWQz/suite-ENG-206/unit-v.log` is an aborted verbose attempt; the first unit log was overwritten by the provisioned run) reported `OK (skipped=56)`. Superseded by run 1.

Not run: `commands.lint` and `commands.build`. `commands.unit` is set, so they are not required. The CI lint steps and `scripts/migration-check.sh` are outside this suite's scope.

## Failures

None.

## Skipped tests

None in the provisioned run.

## Verdict

verdict: PASS
sha: f6b17d4d57d0f94cff3d0df3c48271f8fa599b8f
environment: ok
