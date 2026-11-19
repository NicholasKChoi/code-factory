# Suite gate: batch ENG-105-ENG-106 (suite-2)

Verdict: **PASS**

- Branch: `eng-105-next-sh-unbulleted-items` (standalone, off main, no stack)
- Tip SHA: `18967e52155aaabb84ef7178ac6d63667cbb29dd`
- Scratch checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/suite-ENG-105-ENG-106-a` (detached at the tip; removed after this report)
- Log: `/tmp/suite-ENG-105-ENG-106/suite-ENG-105-ENG-106.unit.log`

## Commands run

- `commands.acceptanceSetup`: empty, skipped.
- `commands.codegen`: empty, skipped.
- `commands.unit` (run through `scripts/run.sh`, full command, not a subset):
  `python3 -m unittest discover -s bot/tests`
  - Summary: `Ran 83 tests in 2.901s` / `OK (skipped=21)`, exit 0.
- `commands.build` and `commands.lint` not run: unit is set, so they are not part of the verdict.
- `git status --porcelain` after the run: empty (clean tree, nothing to fail on codegen).

## Failures

None.

## Skipped tests (not failures)

21 tests skipped. The `discord` module is not installed in this sandbox (`ModuleNotFoundError: No module
named 'discord'`), so the discord bot tests skip. This is the known gap in REPO.md "Tooling gaps"; CI installs
`bot/requirements.txt` and runs them there. These 21 tests were not exercised locally, so the bot-side
coverage of this branch rests on CI.

## Environment

- No runtime version is declared in the repo: no `package.json`, `.nvmrc`, `.node-version`, `.python-version`,
  `.tool-versions`, or `go.mod`. `commands.shellSetup` is empty.
- Installed: Python 3.12.3 (`python3`). No declared version to compare against, so no mismatch.
- `discord.py` missing (see Skipped tests). Install command, if the owner wants it run locally:
  `pip install -r bot/requirements.txt` in a venv (the sandbox lacks `python3-venv`).
- `CLAUDE_PLUGIN_ROOT` was not set in the shell; `run.sh` was invoked from `/home/choin/git/code-factory/scripts/run.sh`.
- Scratch-create note: `checkout.sh` needs the literal `PROJECT_DIR` path, not the `$PROJECT_DIR` shell variable,
  because shell variables do not persist between calls. The first attempt with an unset variable exited 2
  (`bad project slug`) and created nothing; the retry with the literal path succeeded.
