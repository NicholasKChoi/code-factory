# ENG-138 CI-parity suite gate

Branch: eng-138-mutation-record-untracked-fails-closed
Top-of-stack SHA: 2c1d0677d4ccac19077085d853a58cca98eb56e3 (base main)
Scratch: suite-ENG-138 (removed)

## Verdict: PASS (with skipped tests)

Command run: `python3 -m unittest discover -s bot/tests` (REPO.md `commands.unit`)
Summary: `Ran 114 tests in 6.581s`, `OK (skipped=37)`, exit 0.
Log: `${TMPDIR:-/tmp}/suite-ENG-138/suite-ENG-138.unit.log`

The 37 skips are all `discord.py not installed` in `test_discord.py`. This is the known local gap in REPO.md
(Tooling gaps); CI installs `bot/requirements.txt`, so those tests run there. Classified environmental. They
were not run, so this gate does not cover the discord bot tests.

Not run: `commands.acceptanceSetup` (empty), `commands.codegen` (empty), `commands.acceptance` (not in the
gate's step list). `commands.build` and `commands.lint` not run because `commands.unit` is set.

Tree: `git status --porcelain` empty after the run. No dirty tree.

## Environment

- `commands.shellSetup` is empty, so no runtime was loaded through run.sh.
- No runtime declared: no `package.json`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod` in the checkout. No mismatch to report.
- Installed: Python 3.12.3. `discord` module absent (see skips above). Install for local runs: `pip install -r bot/requirements.txt` in a venv (sandbox lacks `python3-venv`).

## FAIL

None.

## BLOCKER

None.
