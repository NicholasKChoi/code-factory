# Suite report: batch ENG-091-ENG-091

**Verdict: PASS** (unit suite, with 21 known environmental skips)

- Branch: eng-091-squash-commit-type-badge-and-body
- Branch SHA: 0ecd603ce80c8d2178302219e1c9c01bba5b35e4
- Scratch checkout: suite-ENG-091-ENG-091 (removed after this report)

## Commands run

- `commands.acceptanceSetup`: empty, not run.
- `commands.codegen`: empty, not run.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`), run in the scratch checkout. Log: `/tmp/suite-ENG-091-ENG-091/suite-ENG-091-ENG-091.unit.log`.
  - Summary: `Ran 83 tests in 2.496s` / `OK (skipped=21)`, exit 0.
  - The 21 skips are all `@unittest.skipIf(discord is None, "discord.py not installed")` in `bot/tests/test_discord.py`, `test_board.py`, and `test_sync.py`. This matches the REPO.md known gap (discord.py not installed in a fresh sandbox; CI installs it). Classified environmental, not a failure. Not verified in CI, which installs discord.py and runs these tests there.
- `commands.build` and `commands.lint` were not run, because `commands.unit` is set.
- `git status --porcelain` after the run: empty, tree clean.

## Failures

None.

## Environment

- No runtime version file is declared in the repo (no `package.json`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod`). `commands.shellSetup` is empty, so nothing was sourced.
- Installed: Python 3.12.3, bash 5.2.21, git 2.43.0, shellcheck 0.9.0.
- Missing locally: `discord` Python package (see skips above). Install with `pip install -r bot/requirements.txt` in a venv to run the 21 skipped tests. The sandbox lacks `python3-venv`, so this may need a different install route.
