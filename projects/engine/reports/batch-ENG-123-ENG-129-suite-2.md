# batch-ENG-123-ENG-129 suite-2 (CI-parity suite gate)

## Verdict: PASS

- Ref under test: `cbfe2ff8440b36d0ab18b07651adf89c189fd831` (branch `eng-123-rebase-script-agent-on-conflict`)
- Scratch: `suite-ENG-123-ENG-129-a`, created by `checkout.sh scratch` at the ref. HEAD verified equal to the ref.
- Command: `commands.unit` exactly, `python3 -m unittest discover -s bot/tests`, run through `run.sh` with the scratch as the dir.
- Summary line: `Ran 114 tests in 6.521s` / `OK (skipped=37)`, exit 0.
- Log: `${TMPDIR:-/tmp}/suite-ENG-123-ENG-129/suite-ENG-123-ENG-129.unit.log` (outside the scratch and worktreeRoot).
- `commands.acceptanceSetup` empty, not run. `commands.codegen` empty, not run. `commands.acceptance` not run (suite gate runs unit only, per the batch instruction).
- `git status --porcelain` in the scratch after the run: clean.

## Failures

None.

## Skipped tests (environmental)

37 tests skipped because `discord.py` is not installed in this sandbox (`ModuleNotFoundError: No module named 'discord'`). REPO.md "Tooling gaps" documents this; CI installs `bot/requirements.txt`, so those tests run there. They were not executed in this run, so the bot-side coverage for this ref is unverified locally. Installing discord.py was not attempted (no venv in the sandbox).

## Environment

- No runtime version is declared in the repo: no `engines` in `package.json` (no package.json), no `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod`.
- `commands.shellSetup` is empty; the interpreter is the system `python3` 3.12.3.
- No mismatch to report.
- Missing dependency: `discord.py` (see Skipped tests). Install command, if the owner wants the skipped tests run locally: `pip install -r bot/requirements.txt` inside a venv (`python3-venv` is absent in the sandbox).

## Scratch cleanup

Scratch removal is attempted after this report is written (see the handback for the result).
