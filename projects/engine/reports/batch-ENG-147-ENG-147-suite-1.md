# Suite report: batch ENG-147-ENG-147 (suite-1)

## Verdict: PASS (unit command), with a coverage note

- Command run: `python3 -m unittest discover -s bot/tests` (`commands.unit`, unchanged), run through `run.sh` in the scratch checkout.
- Summary line: `Ran 113 tests in 6.506s` / `OK (skipped=36)`, exit 0.
- Branch: `eng-147-bot-pid-sigpipe-under-pipefail`, tip `6d8a38d2bba2c3788d289bff5921b99bc8d4c754`.
- Full log: `/tmp/suite-ENG-147-ENG-147/suite-ENG-147-ENG-147.unit.log`.
- Post-run `git status --porcelain` in the scratch: empty (clean tree). No codegen is configured.

### Coverage note

- The batch changes `scripts/question-bot.sh`, `scripts/state-version.sh`, `scripts/upgrade-plan.sh`, `tests/acceptance/fixture.py`, and three acceptance specs (`test_question_bot_pid.py`, `test_state_version.py`, `test_upgrade_plan.py`), plus `CHANGELOG.md`.
- None of these are in `bot/tests`, so the unit verdict does not exercise the changed code. The changed scripts and specs are covered by `commands.acceptance`, which is not part of this gate's run.
- The 36 skips are all discord bot tests. `discord.py` is not installed in this sandbox (`ModuleNotFoundError: No module named 'discord'`), which is the known tooling gap in REPO.md. This is environmental and not a failure. CI installs discord.py and runs those tests.

## Environment

- Runtime: Python 3.12.3, git 2.43.0, shellcheck at `/usr/bin/shellcheck`.
- Declared runtime files: none in the repo (no `package.json`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, `go.mod`). No version mismatch to report.
- `commands.shellSetup`, `commands.acceptanceSetup`, and `commands.codegen` are all empty in REPO.md, so none ran.
- Known gap: `discord.py` missing (see Coverage note). Install with `pip install discord.py` in a venv (`bot/requirements.txt`) to run the 36 skipped tests locally.

## Failures

None.

## Cleanup

- Scratch checkout `suite-ENG-147-ENG-147` removed via `checkout.sh remove` after this report was written (result is reported in the handback message).
