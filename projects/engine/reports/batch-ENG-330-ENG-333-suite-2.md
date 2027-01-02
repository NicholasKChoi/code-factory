# Suite report: batch ENG-330 to ENG-333 (suite-2)

Base: origin/main. Top of stack: eng-333-drive-notices-digest at e60c851f7b1ae5a8c71189e4ff309333a60eaf0f.
Branches in the stack: eng-330-trust-rule-issue-readers, eng-332-board-digest-auto-fields, eng-333-drive-notices-digest.

## Run

- Scratch checkout: `checkout.py scratch` created `suite-ENG-330-ENG-333` at e60c851f7b1ae5a8c71189e4ff309333a60eaf0f (exit 0). HEAD matches the SHA.
- `commands.shellSetup`, `commands.codegen`, and `commands.acceptanceSetup` are all empty in REPO.md, so no setup or codegen step ran.
- Command: `python3 -m unittest discover -s bot/tests` (commands.unit), run through `run-command.py` in the scratch checkout, output teed to `/tmp/code-factory-scratch/suite-ENG-330-ENG-333/unit.log`.
- Summary line: `Ran 162 tests in 27.996s` then `OK`. No skipped count in the output, and no line in the log mentions a skip.
- Tracebacks in the log (`boot drive start failed`, `drive request not read`, `PermissionError`) come from tests that exercise those error paths on purpose; every test reported OK.
- Tree after the run: `git status --porcelain` empty, exit 0. Nothing dirty after the run.
- `commands.lint`, `build`, and the acceptance suite were not run: the unit command is set, so it gives the verdict, as common.md Processes and step 4 direct.

## Skipped tests

None.

## FAIL

None.

## Environment

- No runtime version file is declared in the repo (no `engines`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod`). The runtime is Python 3.12 (`/usr/lib/python3.12` in the traceback paths). Nothing to compare, so no mismatch.
- environment: ok

## Verdict

verdict: PASS
sha: e60c851f7b1ae5a8c71189e4ff309333a60eaf0f
environment: ok
