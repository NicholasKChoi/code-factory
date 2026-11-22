# Suite gate: batch ENG-127-ENG-127 (suite-2)

Verdict: PASS (unit suite green; 37 discord-bot tests skipped for a missing dependency, environmental)

- Branch: eng-127-rule-exceptions-designed-out-or-scripted
- Tip SHA tested: f4d83629c3870224d34f13957ae2d18d7a050889
- Scratch checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/suite-ENG-127-ENG-127 (removed after this report)

## Commands

- `commands.unit` (exact): `python3 -m unittest discover -s bot/tests`, run via run.sh in the scratch checkout.
  Log: /tmp/suite-ENG-127-ENG-127/suite-ENG-127-ENG-127.unit.log (outside the checkout, because no scratchpad
  directory was set and TMPDIR was unset).
  Summary: `Ran 114 tests in 6.537s` / `OK (skipped=37)`.
- `commands.acceptanceSetup`: empty, not run.
- `commands.codegen`: empty, not run.
- `commands.build` / `commands.lint`: not run; `commands.unit` is set, so the fallback does not apply.
- Full `commands.acceptance` is not part of this suite gate (only the manager's acceptance-test role runs it).

## Tree state

`git status --porcelain` after the run: empty. Git reports the scratch HEAD as f4d83629c3870224d34f13957ae2d18d7a050889.

## Skipped tests

37 skipped tests are the discord bot tests. `discord.py` (bot/requirements.txt) is not installed in this sandbox
(`ModuleNotFoundError: No module named 'discord'`). This is the known gap in REPO.md "Tooling gaps"; CI installs it.
Classification: environmental. These tests were not run here, so the bot-side coverage of this batch is
unverified locally. Nothing in this batch is known to touch the bot.

## Environment

- Python 3.12.3 (via run.sh, shellSetup empty).
- The repo declares no runtime version: no `engines`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod`. No mismatch to report.
- Missing: `discord.py`. Install with `pip install -r bot/requirements.txt` (in a venv if the system Python needs one).

## Failures

None.
