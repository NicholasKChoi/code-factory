# Suite report: batch ENG-107 (standalone docs)

Verdict: PASS

- Branch: eng-107-guide-lean-mode (base main)
- Tip SHA: 25c75dcce0f0135c82a233acf035e3518bd93603
- Scratch checkout: suite-ENG-107-ENG-107 (removed after this report)
- Command run: `python3 -m unittest discover -s bot/tests` (commands.unit, run through run.sh, full suite)
- Summary line: `Ran 91 tests in 3.895s` / `OK (skipped=21)`, exit 0
- Log: /tmp/suite-ENG-107-ENG-107/suite-ENG-107-ENG-107.unit.log
- commands.acceptanceSetup and commands.codegen: both empty in REPO.md, nothing run.
- Tree after run: `git status --porcelain` empty. Clean.

## Skipped tests (environmental)

21 tests skipped with `discord.py not installed` (for example `test_discord.BootDriveTest`). REPO.md "Tooling gaps" documents that discord.py is absent in a fresh sandbox and CI installs it. Classified environmental. Not a failure of this batch.

## Failures

None.

## Environment

- Python 3.12.3 installed. CI pins python-version "3.12" in `.github/workflows/ci.yml`. Match, no mismatch.
- No `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, `go.mod`, or `package.json` in the repo. Nothing else to check.
- Local discord.py missing (see skipped tests). Install: `python3 -m pip install -r bot/requirements.txt` in the venv that `commands.shellSetup` provides (empty here).
- `$TMPDIR` unset and no scratchpad env var, so the log went to `/tmp/suite-ENG-107-ENG-107/`.
