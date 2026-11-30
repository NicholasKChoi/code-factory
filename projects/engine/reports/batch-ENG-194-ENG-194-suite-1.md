# Suite report: batch ENG-194-ENG-194

Task: ENG-194 (branch eng-194-lint-sibling-overlap-warning), standalone, base main.
Suite run SHA: 3e68ca47f7a8fb7b9a3977082bf047751efffc74
Scratch checkout: suite-ENG-194-ENG-194 (created at the SHA, removed after this report).

## PASS

Command: `python3 -m unittest discover -s bot/tests` (commands.unit, run through run.sh, full command)
Log: /tmp/suite-scratch/suite-ENG-194-ENG-194/unit.log
Summary line: `Ran 113 tests in 6.822s` / `OK (skipped=36)`, exit 0.

Skipped tests: all 36 are discord.py-dependent bot tests. discord.py is not installed on this host
(`ModuleNotFoundError: No module named 'discord'`). Installing it failed here: `python3 -m pip` is absent
and `python3 -m venv` lacks ensurepip. CI installs `bot/requirements.txt` (discord.py==2.4.0) and runs them.
The branch diff (`87de979...HEAD`) touches only agents/ticket.md, commands/manage.md, scripts/ticket-lint.py,
and tests/acceptance/test_ticket_lint_siblings.py, none under bot/, so these skips do not cover the change.

Commands not run: commands.acceptanceSetup and commands.codegen are empty, so neither ran.
commands.acceptance (tests/acceptance) is run by acceptance-test, not by this suite.

Tree after the run: `git status --porcelain` is empty (clean).

## Environment

- Declared runtime: none. No package.json, .nvmrc, .node-version, .python-version, .tool-versions, or go.mod
  in the checkout. Installed: Python 3.12.3 (checked through run.sh, shellSetup empty). No mismatch.
- Local gap: discord.py not installed (see skips above). Install command for parity: `pip install -r bot/requirements.txt`
  (pip is not available on this host; CI provides it).

## Verdict
verdict: PASS
sha: 3e68ca47f7a8fb7b9a3977082bf047751efffc74
environment: ok
