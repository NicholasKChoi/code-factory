# Suite report: batch ENG-128-ENG-129

Branch: eng-129-mutation-record-keyed-by-break
Tip SHA: 871cd97c5f8b9830528d5ba98bda1fccdcbee384
Scratch: suite-ENG-128-ENG-129-b (removed)

## Verdict: PASS

- commands.unit: `python3 -m unittest discover -s bot/tests`
  Summary: `Ran 114 tests in 6.502s`, `OK (skipped=37)`, exit 0.
  Log: `${TMPDIR:-/tmp}/suite-ENG-128-ENG-129-b/suite-ENG-128-ENG-129-b.unit.log`
- commands.acceptance: `python3 -m unittest discover -s tests/acceptance`
  Summary: `Ran 568 tests in 240.318s`, `OK`, exit 0.
  Log: `${TMPDIR:-/tmp}/suite-ENG-128-ENG-129-b/suite-ENG-128-ENG-129-b.acceptance.log`
- commands.acceptanceSetup: empty, not run.
- commands.codegen: empty, not run.
- `git status --porcelain` in the scratch checkout after both runs: clean.

## Environment

- No runtime version is declared in the repo (no `engines`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod`). `commands.shellSetup` is empty. Installed: Python 3.12.3. No mismatch.
- The 37 skipped unit tests are all in `bot/tests` and skip with `discord.py not installed`. This is the known local gap in REPO.md (CI installs `bot/requirements.txt`). Environmental, not a failure. The discord bot tests were not exercised here.
- The acceptance run printed `ResourceWarning: unclosed file` lines from several test modules (`test_checks_evidence.py`, `test_merge_message.py`, `test_pull_main.py`). They are warnings only and did not affect the result.

## Failures

None.
