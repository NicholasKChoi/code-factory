# Suite gate: batch ENG-117 to ENG-119 (scratch suite-ENG-118)

Verdict: PASS

Branch: eng-118-request-loop-test-teardown-race
Top-of-stack SHA: 91a678ed6a7d0cbe6e91e769929199cf56898746 (base main)

## Command run

`commands.unit`: `python3 -m unittest discover -s bot/tests`, run through run.sh in the scratch checkout.

- Run 1 (as configured, no discord.py): `Ran 114 tests`, `OK (skipped=37)`. Log: `/tmp/suite-ENG-117-ENG-119/suite-ENG-117-ENG-119.unit.log`.
- Run 2 (discord.py 2.4.0 from `bot/requirements.txt` installed into `/tmp/suite-ENG-117-ENG-119/deps` with uv, put on PYTHONPATH): `Ran 114 tests`, `OK`, zero skipped. Log: `/tmp/suite-ENG-117-ENG-119/suite-ENG-117-ENG-119.unit-with-discord.log`.
- Runs 3 to 5: the same command with discord.py on PYTHONPATH, three more times, all `OK`. No flake seen in the request-loop tests (`test_discord.RequestLoopTest`).

The verdict rests on run 2, the only run that exercised all 37 `test_discord` cases. The traceback in run 2 (`OSError: boom` from `start_boot_drives`) is an intentional failure injected by `test_a_failing_project_does_not_stop_the_next`, logged and handled as designed.

`commands.acceptanceSetup` and `commands.codegen` are empty, so neither ran. `commands.build` and `commands.lint` were not run because `commands.unit` is set.

## Tree

`git status --porcelain` after the runs: empty (clean). Scratch HEAD equals the top-of-stack SHA.

## Environment

- Declared runtime: none. The repo has no `engines`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod`. `commands.shellSetup` is empty.
- Installed: Python 3.12.3 (via run.sh).
- Environmental gap: `discord.py` is not in the sandbox interpreter. Without it, 37 `test_discord` cases skip, including all `RequestLoopTest` cases for the ENG-118 change. This matches REPO.md "Tooling gaps", and CI installs it. System pip is absent, so I used `uv pip install --target` to a scratch dir and set PYTHONPATH for the verdict run only. The repo was not changed.

## Failures

None.

## Scratch cleanup

Scratch removed with `checkout.sh remove` (result in the run log below).
