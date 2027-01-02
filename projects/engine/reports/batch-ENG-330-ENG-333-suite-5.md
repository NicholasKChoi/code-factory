# Suite report: batch ENG-330, ENG-332, ENG-333

Top-of-stack SHA: bb95bf0df0bf21fd3f6f0dd0cf16b5f2057d6350 (branch eng-333-drive-notices-digest)
Branches: eng-330-trust-rule-issue-readers, eng-332-board-digest-auto-fields, eng-333-drive-notices-digest
Base: origin/main

## Run

- Scratch checkout: `checkout.py scratch` created `suite-ENG-330-ENG-333` at bb95bf0 (exit 0). Tree clean after the run.
- `commands.acceptanceSetup` is empty and `commands.codegen` is empty, so the run is the unit command alone.
- `commands.unit`: `python3 -m unittest discover -s bot/tests`, run through `run-command.py` with `commands.shellSetup` empty.
- Log: `/tmp/factory-scratch/suite-ENG-330-ENG-333/unit.log` (outside the checkout and the state dir).
- Summary line: `Ran 162 tests in 28.030s` / `OK`. No skipped tests, no failures, no errors.
- Logged tracebacks inside the run (`boot drive start failed ... boom`, `PermissionError` on `.taken` files in `take_request`) come from tests that exercise those failure paths. The test results are OK.
- `git status --porcelain` after the run: empty.

## Environment

- No declared runtime version: none of `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, `go.mod`, or `package.json` exists at the checkout root. Installed runtime: Python 3.12.3. Nothing to compare, so no mismatch.

## Skipped tests

None.

## Verdict

verdict: PASS
sha: bb95bf0df0bf21fd3f6f0dd0cf16b5f2057d6350
environment: ok
