# CI-parity suite: batch ENG-149-ENG-149

Verdict: **PASS** (unit suite exit 0, 113 tests run, 36 skipped for a missing optional dependency, see Environment).

- Branch: eng-149-question-bot-only-one-board
- Tip SHA: f2a5e4d91497c1471b5081ff2678acb01c50596f
- Scratch checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/suite-ENG-149-ENG-149` (detached at the tip)
- Command: `python3 -m unittest discover -s bot/tests` (`commands.unit` from REPO.md)
- Summary line: `Ran 113 tests in 6.534s` / `OK (skipped=36)`
- Log: `/tmp/claude-1000/-home-choin-git-code-factory/2465ea04-d6fd-4efa-9054-f9dca9acc9cb/scratchpad/suite-ENG-149-ENG-149.unit.log`
- Post-run `git status --porcelain`: empty (clean tree, no codegen configured)

## Steps not run

- `commands.acceptanceSetup` and `commands.acceptance`: not part of the verdict (the verdict comes from `commands.unit`). `tests/acceptance/test_question_bot_only.py`, which covers the ticket's `--only` behavior, was not run by this suite. The ticket's acceptance criteria are checked by the acceptance harness, so a separate acceptance run is needed to confirm them.
- `commands.codegen`: empty in REPO.md, nothing run.
- `commands.build` and `commands.lint`: not run, because `commands.unit` is set.

## FAIL

None.

## Environment

- Runtime: Python 3.12.3. The repo declares no runtime version: no `package.json`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod` at the root. `commands.shellSetup` is empty. No mismatch.
- Skipped tests (36, all in `test_discord`): `ModuleNotFoundError: No module named 'discord'`. `discord.py` (bot/requirements.txt) is not installed in this sandbox, which REPO.md "Tooling gaps" documents. CI installs it, so the discord bot tests did not run here. Classification: environmental. Install with `pip install -r bot/requirements.txt` (a venv may be needed; the sandbox lacks `python3-venv`) to run them locally.
