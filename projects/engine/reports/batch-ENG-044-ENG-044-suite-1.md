# Suite report: batch ENG-044-ENG-044

Verdict: **PASS**

- Branch: eng-044-stacked-sync-lower-rework-copies
- Tip SHA: e9a05385ede683752451d4bd391712b16ecb1f68
- Base: main
- Scratch checkout: suite-ENG-044-ENG-044 (created at the tip SHA, branch listed so it resolved)

## Commands run

- `commands.acceptanceSetup`: empty, not run.
- `commands.codegen`: empty, not run.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`), run through `scripts/run.sh` in the scratch checkout, output teed to `/tmp/suite-ENG-044-ENG-044/suite-ENG-044-ENG-044.unit.log`:
  - Summary: `Ran 71 tests in 1.075s`, `OK (skipped=18)`, exit 0.
  - The 18 skips are the discord.py-dependent bot tests, which REPO.md documents as skipped in a fresh sandbox without discord.py. Environmental, not a failure.
- `git status --porcelain` after the run: empty (clean tree).

## Failures

None.

## Environment

- Runtime pins: no `engines` in package.json (no package.json at repo root), and no `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod`. No version mismatch to report.
- Installed: Python 3.12.3. `commands.shellSetup` is empty.
- Known gap (REPO.md Tooling gaps): discord.py is not installed, so 18 bot tests skip. Install command: `pip install -r bot/requirements.txt` in a venv (the sandbox lacks python3-venv).
- Scratch checkout removal: see the result line below.
