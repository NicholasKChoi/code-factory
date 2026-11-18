# CI-parity suite: batch-ENG-083-ENG-083 (suite-2)

Verdict: PASS (with environmental caveat: 21 bot tests skipped, discord.py not installed)

Branch: eng-083-ticket-lint-invariants-none
Tip SHA: ce4812bbc516b19fe92f56bfd67004bac163d285
Scratch checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/suite-ENG-083-ENG-083 (removed after this report)
Unit log: /tmp/suite-ENG-083-ENG-083/suite-ENG-083-ENG-083.unit.log

## Runs

- commands.codegen: empty, not run.
- commands.acceptanceSetup: empty, not needed.
- commands.unit, run through run.sh in the scratch checkout, output teed to the unit log:
  `python3 -m unittest discover -s bot/tests`
  Summary: `Ran 74 tests in 0.995s` / `OK (skipped=21)`. Exit 0.
- Verbose re-run (`-v`, separate log at /tmp/suite-ENG-083-ENG-083/verbose.log): all 21 skips report `discord.py not installed`. No other skip reason.
- Not run: commands.lint, commands.acceptance. The task asked for commands.unit only. CI also runs lint and `python3 -m unittest discover -s tests/acceptance`; the manager should run those if the parity gate needs them.

## Working tree

`git status --porcelain` after the run: empty. Clean.

## Failures

None.

## Environment

- Runtime: Python 3.12.3 installed. The repo declares no version file (no package.json, .nvmrc, .node-version, .python-version, .tool-versions, go.mod). CI pins Python 3.12, which matches. No mismatch.
- discord.py is not installed in this sandbox, so the 21 bot tests in `bot/tests/test_discord.py` skip locally. REPO.md lists this as a known tooling gap; CI installs it via `bot/requirements.txt`. Those tests did not execute here, so their verdict is not established by this run. Install with `python3 -m pip install -r bot/requirements.txt` in a venv (the sandbox lacks python3-venv) and re-run to cover them.
- Classification of the skips: environmental.

## Cleanup

Scratch checkout removal is run after this report is written. A failed remove is deferred cleanup.
