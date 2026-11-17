# Suite report: ENG-074 (batch-ENG-074-ENG-074, suite-1)

**Verdict: PASS** (commands.unit and commands.acceptance both green)

Branch: `eng-074-coverage-test-prefix-limit-note`
Tip SHA: `b77069160d30fd0d5347e70532291bd48963b1b9`
Base: `main`
Scratch: `suite-ENG-074-ENG-074` (scratch checkout at the tip; removed after this report)

## Runs

- **commands.unit** (`python3 -m unittest discover -s bot/tests`): `Ran 74 tests in 1.030s. OK (skipped=21)`. Exit 0.
  Log: `/tmp/suite-ENG-074-ENG-074/suite-ENG-074-ENG-074.unit.log`
  The 21 skips are the discord bot tests, which need `discord.py` (REPO.md Tooling gaps, known environmental gap; CI installs it).
- **commands.acceptance** (`python3 -m unittest discover -s tests/acceptance`): `Ran 326 tests in 105.413s. OK`. Exit 0, no skips.
  Log: `/tmp/suite-ENG-074-ENG-074/suite-ENG-074-ENG-074.acceptance.log`
- **commands.acceptanceSetup**: empty, not run.
- **commands.codegen**: empty, not run.
- **git status --porcelain** after the runs: clean (no output).

## Diff check

`git diff origin/main...HEAD --stat`: one file, `tests/acceptance/test_allow_coverage.py`, 4 insertions, 0 deletions. The change is a comment block above `PREFIX_BREAKER` that names the two undetected forms (`timeout -k 5 60 bash`, `FOO="a b" bash`) and states that prompts must not use them. No executable line changed, which matches ENG-074 criterion 2. The comment has no ticket id or factory pointer.

## Environment

- Python 3.12.3 (no `engines`, `.nvmrc`, or `.python-version` in the repo to check against; `commands.shellSetup` is empty).
- `discord.py` not installed: 21 bot tests skipped locally (known, see above).
- `shellcheck` not checked here; `commands.lint` was not part of this run.

## Failures

None.
