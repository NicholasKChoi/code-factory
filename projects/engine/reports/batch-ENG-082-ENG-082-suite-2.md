# CI-parity suite: batch ENG-082-ENG-082 (suite-2)

Verdict: PASS (with environmental skips, see Environment)

- Task: ENG-082, branch `eng-082-graph-rework-guard`
- Branch SHA (top of stack): `91ccc75606a429e3c179956fd9220b920dea4395`
- Scratch checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/suite-ENG-082-ENG-082` (created at that SHA, removed after this report)
- Command run: `python3 -m unittest discover -s bot/tests` (REPO.md `commands.unit`, run through `scripts/run.sh`)
- Summary line: `Ran 74 tests in 1.007s` / `OK (skipped=21)`
- Log: `/tmp/suite-ENG-082-ENG-082/suite-ENG-082-ENG-082.unit.log`
- Setup: `commands.shellSetup`, `commands.acceptanceSetup`, and `commands.codegen` are all empty in REPO.md, so none were run.
- Tree after the run: `git status --porcelain` empty; the tree is clean.

## Failures

None.

## Environment

- No runtime version is declared in the repo: no `engines` in `package.json` (no such file), and no `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod`. The installed runtime is Python 3.12.3 (checked through run.sh). Nothing to compare against.
- 21 of 74 tests skipped with `discord.py not installed`. This is the known tooling gap in REPO.md (`Tooling gaps`): `bot/requirements.txt` is not installed in this sandbox. The skipped tests are in `bot/tests/test_discord.py` (`BootDriveTest`, `DiscordTest`, and related classes). They did not run here, so the bot's Discord handlers are unverified by this suite. CI installs `discord.py` and runs them there. To run them locally: `pip install -r bot/requirements.txt` in a venv (the sandbox lacks `python3-venv`).
- Classification of the skips: environmental. No failure to classify.
