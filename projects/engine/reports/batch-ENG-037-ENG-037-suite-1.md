# Suite report: batch ENG-037-ENG-037

## Verdict: PASS

- Command: `python3 -m unittest discover -s bot/tests` (REPO.md `commands.unit`)
- Summary line: `Ran 71 tests in 0.998s` / `OK (skipped=18)`, exit 0
- Branch: eng-037-prose-only-regression-substitute
- Tested SHA: 8f353d737a6131c22c0bc5d96dccb352e9992b7e (base origin/main)
- Log: /tmp/suite-ENG-037-ENG-037/suite-ENG-037-ENG-037.unit.log
- Scratch tree after the run: `git status --porcelain` empty (clean)

## Skips

18 skipped tests are the discord.py tests. REPO.md says discord.py (bot/requirements.txt) is not installed in a fresh sandbox and those tests skip without it. Classified environmental, not a failure. Not verified against a run with discord.py installed.

## Steps not run

- `commands.acceptanceSetup`: empty, nothing to run.
- `commands.codegen`: empty, nothing to run.
- `commands.build` / `commands.lint`: not run; `commands.unit` is set.

## Environment

- Python 3.12.3 (installed). No `.python-version`, `.tool-versions`, `engines`, `.nvmrc`, or `go.mod` in the checkout, so no declared runtime to compare against.
- git 2.43.0 (installed). REPO.md notes the CI runner's git is newer; not a mismatch for this run.
- `shellSetup` is empty.

## Failures

None.

## Remove

Scratch checkout `suite-ENG-037-ENG-037` removed after this report (see handback).
