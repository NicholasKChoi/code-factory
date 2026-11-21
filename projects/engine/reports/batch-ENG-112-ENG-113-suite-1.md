# batch-ENG-112-ENG-113 suite-1

Verdict: PASS (unit suite), with 37 discord-gated tests skipped locally (environmental, see Environment).

## Scope

- ENG-112: branch `eng-112-serve-state-dir`, tip `facd3619df0d38d56395d9ea587e354cd54c6fde`. Verified against the task checkout at `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-112-serve-state-dir`.
- ENG-113: `a286e79`, changes only `docs/guide.md` and `CHANGELOG.md`. Covered by the same run as an independent standalone branch off main, per the manager's instruction. I did not separately check out or verify `a286e79`.
- Scratch checkout: `suite-ENG-112-ENG-113` at `facd3619df0d38d56395d9ea587e354cd54c6fde` (created by `checkout.sh scratch`, exit 0).

## Command run

`commands.unit` exactly as declared in REPO.md: `python3 -m unittest discover -s bot/tests`, run from the scratch checkout.

Summary line: `Ran 111 tests in 6.116s` / `OK (skipped=37)`, exit 0.

Log: `/tmp/suite-ENG-112-ENG-113/suite-ENG-112-ENG-113.unit.log` (outside the checkout and outside `worktreeRoot`; `$TMPDIR` was unset and no scratchpad directory was in the environment).

## Tree state

`git status --porcelain` after the run: empty (clean). No codegen (`commands.codegen` is empty). No `acceptanceSetup` (empty).

## Failures

None.

## Environment

- Runtime: no declared runtime file in the repo (no `package.json`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, `go.mod`). `commands.shellSetup` is empty, so nothing was loaded. Installed: Python 3.12.3. No mismatch to report.
- Skipped tests: 37 tests skip with `discord.py not installed`. `bot/requirements.txt` pins `discord.py==2.4.0`, which is not installed locally. An attempt to install it into a scratch `--target` dir failed because `/usr/bin/python3` has no pip. A rerun with `PYTHONPATH` pointing at an empty dir gave the same result. These 37 tests did not execute in this run. REPO.md notes that CI installs discord.py and runs them there, so the local PASS does not cover them. Fix to get full local parity: install `bot/requirements.txt` into a venv, or `python3-pip`, then rerun the same unit command.
- Environmental, not a diff finding.
