# ENG-121 suite run 10

Verdict: PASS (unit suite green; 37 tests skipped for an environmental reason, see below)

- Branch: eng-121-ticket-lint-invariants-must-list-every-match
- Tip SHA: 7fe13d2270b0720fbc54099fae603d29a7d02123
- Scratch checkout: suite-ENG-121 (created from the tip SHA, removed after this report)
- Command: `python3 -m unittest discover -s bot/tests` (commands.unit, run through run.sh)
- Log: /tmp/suite-ENG-121/suite-ENG-121.unit.log
- Summary line: `Ran 114 tests in 6.511s` / `OK (skipped=37)` / exit 0
- commands.acceptanceSetup: empty, not run. commands.codegen: empty, not run.
- Post-run `git status --porcelain`: clean (no output).

## Failures

None.

## Skips (environmental)

All 37 skips are `discord.py not installed`, from the bot tests. `import discord` fails in this sandbox
(`ModuleNotFoundError`). REPO.md "Tooling gaps" lists this; CI installs bot/requirements.txt
(`discord.py==2.4.0`) so those tests run there. Install locally with `pip install -r bot/requirements.txt`
in a venv to run them.

## Environment

- Runtime: Python 3.12.3 (run.sh, shellSetup empty).
- Declared runtime: none. No `engines`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod` in the repo, so no mismatch.

## Scope note

The ENG-121 change adds cases to `tests/acceptance/test_ticket_lint_invariants.py`. That file runs under
commands.acceptance, not commands.unit, so this run does not cover it.
