# Suite report: batch ENG-117 to ENG-119 (suite 2)

Verdict: PASS (unit suite green; 37 tests skipped for a documented environmental reason)

## Run

- Scratch checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/suite-ENG-117`, created with `checkout.sh scratch` at 70da424e8046b892427b8605a3b2f30af6bcb77c, top branch `eng-117-lock-sh-wait` (single unstacked branch, base main).
- `commands.acceptanceSetup`: empty, not run.
- `commands.codegen`: empty, not run.
- `commands.unit` run in full through `run.sh`: `python3 -m unittest discover -s bot/tests`
- Log: `/tmp/suite-batch-ENG-117-ENG-119/suite-ENG-117-ENG-119.unit.log` (outside the scratch checkout and worktreeRoot).
- Summary line: `Ran 114 tests in 6.532s` / `OK (skipped=37)`
- Branch SHA: 70da424e8046b892427b8605a3b2f30af6bcb77c
- `git status --porcelain` after the run: clean (no output).
- Failures: none.

## Skips

37 tests skipped. Cause: `discord.py` is not installed in the sandbox (`ModuleNotFoundError: No module named 'discord'`). REPO.md "Tooling gaps" documents this, and CI installs it from `bot/requirements.txt`, so these tests run there. Classified environmental. Not verified against CI.

## Environment

- Runtime: Python 3.12.3 installed (via `run.sh`). `ci.yml` pins `python-version: "3.12"` (`actions/setup-python@v5`). Match.
- No `engines`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod` in the repo; no version to check beyond the CI pin.
- Tooling: `discord.py` missing (see Skips).

## Failures

None.

## Out of scope

- Acceptance suite (`commands.acceptance`) was not run; only acceptance-test runs it (common.md Processes).
