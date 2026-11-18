# CI-parity suite: batch ENG-081-ENG-081 (suite-2)

## Verdict: PASS (unit), with environmental skips

- Branch: eng-081-mutation-check-tables-and-assertions
- Tip SHA: 633d561c50908c0487e48609a4471ea2f332de1f (scratch checkout HEAD matched)
- Command: `python3 -m unittest discover -s bot/tests` (commands.unit, full command, run through run.sh)
- Summary: `Ran 74 tests in 1.004s`, `OK (skipped=21)`, exit 0
- Log: /tmp/suite-ENG-081-ENG-081/suite-ENG-081-ENG-081.unit.log
- Tree after run: `git status --porcelain` empty (clean, no codegen configured)

## Skips

21 skips, all in `bot/tests/test_discord.py`, guarded by `@unittest.skipIf(discord is None, "discord.py not installed")`.
`import discord` fails in this sandbox (ModuleNotFoundError). Classified **environmental**: REPO.md "Tooling gaps"
documents this, and CI installs bot/requirements.txt so these run there. The discord tests were not verified locally.

## Not run

- `commands.acceptanceSetup`: empty, nothing to run.
- `commands.codegen`: empty, no codegen step.
- `commands.acceptance`: not part of this suite gate (acceptance-test role).
- `build` and `lint`: not run, since `commands.unit` is set.

## Failures

None.

## Environment

- Runtime: Python 3.12.3 (system `python3`). No `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`,
  `go.mod`, or `engines` file in the repo, and `commands.shellSetup` is empty, so there is no declared version to compare.
- Missing dependency: `discord.py` (install: `pip install -r bot/requirements.txt` in a venv; the sandbox lacks
  `python3-venv`). Causes the 21 skips above.
- Scratch checkout removal: see the suite run result in the caller summary.
