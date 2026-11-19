# Suite report: batch ENG-105-ENG-106 (suite-3)

## Verdict: PASS

- Branch: eng-106-spec-gate-standard (standalone, independent of main, no stack)
- Branch SHA: 082564a6fcc16a633c2e668c985e32312dfb7848
- Scratch checkout: suite-ENG-105-ENG-106-b (created at the SHA; tree clean after the run)
- Command: `commands.unit` = `python3 -m unittest discover -s bot/tests` (run through run.sh)
- Summary line: `Ran 83 tests in 2.917s` / `OK (skipped=21)`, exit 0
- Log: `/tmp/suite-ENG-105-ENG-106/suite-ENG-105-ENG-106.unit.log` (outside the checkout)
- Verbose rerun (`discover -v`, log at `/tmp/suite-ENG-105-ENG-106/verbose.log`): the 21 skips are all `discord.py not installed`.
- `commands.acceptanceSetup` and `commands.codegen` are empty; neither ran. `commands.build` and `commands.lint` were not run because `commands.unit` is set.
- `git status --porcelain` after the run: empty.

## Failures

None.

## Skips (environmental, not failures)

21 tests in the discord bot suite skipped with `discord.py not installed`. REPO.md "Tooling gaps" lists this as a known local gap; CI installs `bot/requirements.txt`, so those tests run there. They were not executed in this run, so the bot tests are unverified locally.

## Environment

- Python: 3.12.3 installed. The repo declares no `engines`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod`. `.github/workflows/ci.yml` pins `python-version: "3.12"`, which matches. No mismatch.
- `commands.shellSetup` is empty; nothing was sourced.
- The `discord.py` skip above is the only environmental item.
