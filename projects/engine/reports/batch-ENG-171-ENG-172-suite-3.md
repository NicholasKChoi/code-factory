# Suite report: batch ENG-171-ENG-172 (suite-3)

## PASS (with caveat)

- Branch: eng-172-retro-gather-script
- Branch SHA: 44b8169848bee5b68a578f001e7d033deab4c632
- Scratch checkout: suite-ENG-171-ENG-172-b (removed cleanly)
- Command run: `python3 -m unittest discover -s bot/tests` (commands.unit, run through run.sh)
- Summary line: `Ran 113 tests in 6.804s` / `OK (skipped=36)`, exit 0
- Log: `<scratchpad>/suite-ENG-171-ENG-172/unit.log` (scratchpad fell back to a `mktemp` dir under `$TMPDIR` or `/tmp`)
- commands.acceptanceSetup and commands.codegen are empty; neither was run.
- `git status --porcelain` after the run: clean.

Caveat: 36 of 113 tests were skipped because `discord.py` is not installed locally. `bot/tests/test_discord.py` gates its import on `discord` (line 19). REPO.md says CI installs `bot/requirements.txt`, so those tests run in CI and were not verified here. Installing into a scratch venv or `--target` dir was not possible: the system python3 has no `ensurepip` and no `pip` module. A CI run or a host with pip is needed to clear the skipped tests.

## FAIL

None.

## BLOCKER

None.

## Environment

- No runtime version is declared in the repo: no `package.json`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod`. `commands.shellSetup` is empty.
- Installed: Python 3.12.3 (`/usr/bin/python3`). No declared version to compare against.
- Missing dependency: `discord.py==2.4.0` (from `bot/requirements.txt`) is not installed. Install command: `pip install -r bot/requirements.txt`. This is the cause of the 36 skips above. It is an environmental gap, not a test failure.
- Local pip is unavailable (`/usr/bin/python3: No module named pip`); `python3 -m venv` also fails (needs `python3.12-venv`, `apt install python3.12-venv`).
