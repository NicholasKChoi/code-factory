# Suite report: batch ENG-205-ENG-205

Top branch: eng-205-review-only-data-is-runnable
Tip SHA run: 119cd2d0841df708970bd06c724b4c87b3fce7b2
Base: main
Scratch checkout: suite-ENG-205-ENG-205 (created at the tip SHA, removed after this report)

## Run

- `commands.shellSetup`: empty. No runtime wrapper.
- `commands.acceptanceSetup`: empty, not needed.
- `commands.codegen`: empty, skipped.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`), run through `run.sh`, log at
  `/tmp/scratchpad-suite/suite-ENG-205-ENG-205/unit.log`:
  - summary: `Ran 118 tests in 6.827s` / `OK (skipped=41)`, exit 0.
  - The 41 skips are the discord bot tests. `discord.py` (bot/requirements.txt) is not installed in
    this sandbox, and `pip` is absent (`/usr/bin/python3: No module named pip`), so it could not be
    installed here. REPO.md "Tooling gaps" documents this; CI installs it and runs those tests there.
    Classified environmental. These 41 tests did not run here, so this PASS does not cover them.
- Tree after the run: `git status --porcelain` empty.

## Environment

- No runtime version is declared in the repo: no `engines`, `.nvmrc`, `.node-version`,
  `.python-version`, `.tool-versions`, or `go.mod`. Installed: Python 3.12.3. Nothing to mismatch.
- Missing module: `discord.py==2.4.0` (bot/requirements.txt). Install command for a local run:
  `python3 -m pip install -r bot/requirements.txt` in a venv (the sandbox lacks `python3-venv`
  and `pip`).

## Failures

None.

## Verdict

verdict: PASS
sha: 119cd2d0841df708970bd06c724b4c87b3fce7b2
environment: ok
