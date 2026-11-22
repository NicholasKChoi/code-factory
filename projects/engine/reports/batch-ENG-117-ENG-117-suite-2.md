# Suite gate: batch ENG-117-ENG-117

- Branch: eng-117-lock-sh-wait (base main)
- Top-of-stack SHA: dd13315c556e5be18d391ac19f402e45f1858752
- Scratch checkout: suite-ENG-117-ENG-117 (removed after this report)
- Command: `commands.unit` = `python3 -m unittest discover -s bot/tests`, run via run.sh in the scratch checkout
- Log: /tmp/suite-ENG-117-ENG-117/suite-ENG-117-ENG-117.unit.log

## Verdict: PASS

Summary line: `Ran 114 tests in 6.501s` / `OK (skipped=37)`. Exit status 0.

No failures, no errors.

## Skips (environmental)

All 37 skips are `discord.py not installed`, from the discord bot tests (for example `test_discord.BootDriveTest`). `discord` is not importable in this sandbox (`ModuleNotFoundError`). This matches the REPO.md "Tooling gaps" note. CI installs `bot/requirements.txt`, so those tests did not run here and their result is unverified by this gate. Run them in CI or install discord.py into a venv to cover them.

## Environment

- Python: installed 3.12.3. The repo declares no runtime version: no `package.json`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod` exists in the checkout. No mismatch to report.
- `commands.shellSetup`, `commands.acceptanceSetup`, and `commands.codegen` are all empty in REPO.md, so none were run.
- Missing module: `discord.py`. Install command: `pip install -r bot/requirements.txt` inside a venv (the sandbox lacks `python3-venv`, so this may need a user-level or system install).

## Tree state

`git status --porcelain` after the run: empty (clean). No codegen configured, so no codegen diff check applies.

## Notes

- The `scratchpad` environment variable was unset, so the log is under `/tmp/suite-ENG-117-ENG-117/`.
- The `PROJECT_DIR` shell variable was unset in the agent shell. The path from the launch prompt was used literally.
