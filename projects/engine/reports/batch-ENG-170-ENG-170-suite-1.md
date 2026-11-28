# CI-parity suite: batch ENG-170-ENG-170

Branch: eng-170-acceptance-leaks-bot-wrappers (base main)
Top-of-stack SHA: adfd4e84256f4b1f5c7c8d674d1d3e76024fe19f
Scratch: worktrees/suite-ENG-170-ENG-170 (removed after this report)

## Verdict: PASS

- Command: `python3 -m unittest discover -s bot/tests` (commands.unit, run via scripts/run.sh)
- Summary line: `Ran 113 tests in 6.677s` / `OK (skipped=36)`
- Log: /tmp/suite-ENG-170-ENG-170/suite-ENG-170-ENG-170.unit.log
- Tree after run: `git status --porcelain` empty (clean)
- commands.acceptanceSetup and commands.codegen are empty in REPO.md; not run.
- commands.acceptance (tests/acceptance) was not part of the requested gate and was not run.

## Caveat (environmental)

36 of 113 tests skipped with `discord.py not installed`. This matches the known tooling gap in REPO.md
(discord.py is absent in a fresh sandbox; CI installs it). The discord bot tests were therefore not
exercised here. A CI run is needed to cover them.

## Environment

- No runtime version is declared in the repo (no package.json, .nvmrc, .node-version, .python-version,
  .tool-versions, or go.mod). Installed: Python 3.12.3. No mismatch to report.
- commands.shellSetup is empty; run.sh executed the command directly.

## Failures

None.
