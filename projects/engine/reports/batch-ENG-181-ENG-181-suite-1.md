# Suite report: batch ENG-181-ENG-181 (ENG-181)

Branch: `eng-181-requirechecks-unrun-workflow`, base `main`, tip `534ed38228cdea411540c3a8d1f103e9a8e00a0c`.

## Run

- Scratch checkout: `checkout.sh scratch` at the tip, top branch listed. Created cleanly, HEAD matches the tip.
- Runtime: no runtime version is declared in the repo (no `engines`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod`). Nothing to compare.
- `commands.acceptanceSetup`: empty, not run.
- `commands.codegen`: empty, not run.
- `commands.unit` run in full: `python3 -m unittest discover -s bot/tests`, output at `/tmp/suite-ENG-181-ENG-181/unit.log`.
- `git status --porcelain` after the run: empty (clean tree).

## PASS

- Command: `python3 -m unittest discover -s bot/tests`
- Summary line: `Ran 113 tests in 6.945s` / `OK (skipped=36)`
- Branch SHA: `534ed38228cdea411540c3a8d1f103e9a8e00a0c`

The 36 skips are the discord bot tests. `import discord` fails in this sandbox (`ModuleNotFoundError: No module named 'discord'`). REPO.md `## Tooling gaps` documents this local gap, and CI installs discord.py, so these are environmental and do not affect the verdict. They were not run here.

## Environment

- No runtime version declared, so no mismatch.
- discord.py missing locally: 36 bot tests skipped (see above).

## Verdict

verdict: PASS
sha: 534ed38228cdea411540c3a8d1f103e9a8e00a0c
environment: ok
