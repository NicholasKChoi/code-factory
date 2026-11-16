# Suite gate: batch ENG-046-ENG-046

Verdict: **PASS**

- Branch: eng-046-replay-guard-message-when-origin-did-not-move (listed as the top branch)
- Tip SHA: 80726c9b7049a87a1248101b9bea941f607c5164
- Base: main
- Scratch checkout: suite-ENG-046-ENG-046 at the tip SHA, removed after the run (clean remove)

## Commands

- `commands.shellSetup`: empty, no setup run.
- `commands.acceptanceSetup`: empty, not needed.
- `commands.codegen`: empty, not run.
- `commands.unit` (run through run.sh): `python3 -m unittest discover -s bot/tests`
  - Summary: `Ran 71 tests in 1.028s` / `OK (skipped=18)`, exit 0
  - Log: `/tmp/suite-ENG-046-ENG-046/suite-ENG-046-ENG-046.unit.log`
  - The 18 skips are the known gap in REPO.md "Tooling gaps" (discord.py not installed). Environmental, expected, not a failure.
- Post-run `git status --porcelain`: empty, tree clean.

## Environment

- Python 3.12.3 installed. The repo declares no runtime version (no `engines`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod`), so there is no mismatch to report.
- discord.py missing: 18 bot tests skip (REPO.md known gap).

## Failures

None.
