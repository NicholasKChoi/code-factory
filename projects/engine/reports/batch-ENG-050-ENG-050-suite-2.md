# Suite report: batch ENG-050-ENG-050 (suite-2)

Verdict: PASS (unit), with 21 discord tests skipped for a known local tooling gap.

- Branch: eng-050-stale-worktree-admin-dirs-fetch-gc
- Top-of-stack SHA: aef02b3336c1316271ddcfc3a179d63101552e62 (verified in the scratch checkout)
- Scratch: suite-ENG-050-ENG-050, created by checkout.sh scratch, removed cleanly.

## Command

`python3 -m unittest discover -s bot/tests` (REPO.md `commands.unit`, run exactly)

Log: /tmp/suite-ENG-050-ENG-050/suite-ENG-050-ENG-050.unit.log (TMPDIR and scratchpad were unset, so the log went under /tmp, outside the checkout)

Summary line: `Ran 74 tests in 1.003s` / `OK (skipped=21)` / exit 0

## Skips

All 21 skips are in `test_discord` with the reason `discord.py not installed`. This matches the REPO.md "Tooling gaps" note: CI installs discord.py, so those tests run there. They are environmental, not failures. The full discord suite was not exercised locally.

## Tree state

`git status --porcelain` after the run: clean (no output). Nothing was committed or pushed.

## Failures

None.

## Environment

- `commands.shellSetup` is empty, so no runtime setup was loaded.
- `commands.acceptanceSetup` is empty and `commands.codegen` is empty. Neither was run.
- No `package.json`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod` in the repo, so no runtime version was declared. Installed: Python 3.12.3.
- Missing locally: `discord.py` (bot/requirements.txt). Install with `pip install -r bot/requirements.txt` to run the 21 skipped tests.
