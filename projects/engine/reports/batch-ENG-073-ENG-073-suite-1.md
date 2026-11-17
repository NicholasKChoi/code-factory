# Suite gate: ENG-073 (batch ENG-073-ENG-073, suite 1)

Verdict: **PASS**

Branch: `eng-073-allow-rules-prompt-called-scripts`
Tip SHA: `f592c4215ce17b74ac0b228fcae0f44835c4a76c`
Scratch checkout: `suite-ENG-073-ENG-073` at that SHA, clean after both runs (`git status --porcelain` empty).

## Results

- **commands.unit** (`python3 -m unittest discover -s bot/tests`): PASS. `Ran 74 tests`, `OK (skipped=21)`. The skips are the discord bot tests, which need `discord.py` (not installed locally; REPO.md Tooling gaps). Log: `/tmp/suite-ENG-073-ENG-073/suite-ENG-073-ENG-073.unit.log`.
- **commands.acceptance** (`python3 -m unittest discover -s tests/acceptance`): PASS. `Ran 326 tests in 106.138s`, `OK`. This includes `test_allow_coverage.py` and the `allow.sh` checks. Output carries only ResourceWarnings from `test_checkout.py` (unclosed files in test helpers); they do not fail the run. Log: `/tmp/suite-ENG-073-ENG-073/suite-ENG-073-ENG-073.acceptance.log`.
- **commands.acceptanceSetup**: empty, not run.
- **commands.codegen**: empty, not run.
- **commands.build / commands.lint**: not run (`commands.unit` is set).
- **Dirty tree check**: `git status --porcelain` empty after both runs. No codegen, so nothing to diff.

## Environment

- No runtime version declaration in the repo (no `engines`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod`; no `package.json`). Nothing to compare.
- Installed through run.sh: Python 3.12.3, git 2.43.0.
- `commands.shellSetup` is empty, so no environment setup ran.

## Failures

None.
