# Suite report: batch ENG-325-ENG-325 (ENG-325, branch eng-325-parse-reset-date-d-forms)

## Run

- Scratch checkout: `suite-ENG-325-ENG-325` created by `checkout.py scratch` at SHA `938a4731408242cbe777433726269451d97a269b` (branch `eng-325-parse-reset-date-d-forms` listed as the top branch, base origin/main).
- HEAD of scratch confirmed: `938a4731408242cbe777433726269451d97a269b`.
- `commands.shellSetup`: empty. `commands.codegen`: empty. `commands.acceptanceSetup`: empty, so no setup export was needed.
- `commands.unit` (full command, verdict source): `python3 -m unittest discover -s bot/tests`, run through `run-command.py`.
- Result: `Ran 163 tests in 7.957s` / `OK (skipped=67)`. Exit 0.
- Log: `/tmp/claude-0/s/199709481878/scratchpad/suite-ENG-325-ENG-325/unit.log`.
- A second run with `-v` (same command, `discover -v -s bot/tests`) was used only to read the skip reasons. Log: `/tmp/claude-0/s/199709481878/scratchpad/suite-ENG-325-ENG-325/unit-verbose.log`.
- `git status --porcelain` in the scratch after the run: empty (clean tree).

## Skipped tests

67 skipped, 0 failed. Both causes below are named in REPO.md `## Tooling gaps`, so both skips are permitted and stated; the verdict stays PASS.

- 66 tests: skipped `'discord.py not installed'`. Cause: `discord.py` (bot/requirements.txt) is not installed in the factory sandbox. REPO.md `## Tooling gaps` names it as missing and states the local skip condition (CI installs it).
- 1 test: skipped `'root reads any file'`. Cause: the sandbox runs as root, which ignores file permissions. REPO.md `## Tooling gaps` names root-only skips with the `root ` reason prefix and states they run in CI.

The 67 skips are part of the 163-test count. The skip tests are not included in the pass count.

Note: the root-only skip line this run relied on is already present in REPO.md (`## Tooling gaps`, line 153). The status of the push and the engine run the owner asked for are outside this suite gate and were not done here.

## Failures

None.

## Environment

- No runtime version file is declared in the repo (no `engines` in `package.json`, no `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod` at the scratch root). Nothing to compare.
- Installed python through `run-command.py`: `Python 3.13.18`.
- `environment: ok`.

## Command failures and workarounds

- `python3 -m unittest -v discover -s bot/tests` (first attempt, wrote to the verbose log): exit 2, `unrecognized arguments: -s bot/tests`. Cause: my flag order (`-v` before `discover`). Re-ran with `discover -v -s bot/tests`, which succeeded. No workaround of a permission or policy.
- No other command was denied or blocked.

## Verdict

verdict: PASS
sha: 938a4731408242cbe777433726269451d97a269b
environment: ok
