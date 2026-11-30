# Suite report: batch ENG-200-ENG-200

Top branch: eng-200-lint-bad-path-argument
SHA run: 989f0f42dd2cfcfcd9ba4c0b89216bae5684a76e
Scratch: suite-ENG-200-ENG-200 (created at the tip SHA, removed after this report)

## Commands

- commands.shellSetup: empty, nothing sourced.
- commands.acceptanceSetup: empty, not run.
- commands.codegen: empty, not run.
- commands.unit: `python3 -m unittest discover -s bot/tests`, run in full. Log at `/tmp/cf-scratch-1796003875/suite-ENG-200-ENG-200/unit.log`. The log is outside the scratch checkout and outside worktreeRoot.

## Result

PASS. `Ran 113 tests in 6.712s`, `OK (skipped=36)`, exit 0.

All 36 skips are `skipped 'discord.py not installed'`. The sandbox lacks discord.py (`ModuleNotFoundError: No module named 'discord'`). CI installs `bot/requirements.txt`, so those tests run there. This is environmental and does not fail the verdict. Those tests are in `bot/tests`, not in the ticket-lint path ENG-200 changes, but CI's run of them is not verified here.

## git status

`git status --porcelain` in the scratch checkout is empty. The tree is clean after the run.

## Environment

No runtime version is declared. The repo has no `package.json`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod`. The only runtime is Python 3.12.3 (`python3 --version`), and nothing constrains it. Result: `environment: ok`.

## Verdict
verdict: PASS
sha: 989f0f42dd2cfcfcd9ba4c0b89216bae5684a76e
environment: ok
