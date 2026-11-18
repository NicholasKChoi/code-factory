# Suite report: batch ENG-095-ENG-095

Verdict: **PASS**

- Branch: eng-095-reconcile-cleans-merge-body
- Branch SHA: 8d9f22bdbed59c06613a7f79552315cfc0096418 (scratch checkout at this SHA, tree clean)
- Command: `python3 -m unittest discover -s bot/tests` (via `scripts/run.sh`; `commands.unit` from REPO.md)
- Summary line: `Ran 83 tests in 2.525s` / `OK (skipped=21)`, exit 0
- Log: `${TMPDIR:-/tmp}/suite-ENG-095-ENG-095/suite-ENG-095-ENG-095.unit.log` (outside the checkout)
- Skips: all 21 are `discord.py not installed`, the known local tooling gap in REPO.md (CI installs discord.py and runs them). Not a failure.
- `commands.acceptanceSetup` and `commands.codegen`: empty in REPO.md, not run.
- `git status --porcelain` after the run: empty, tree clean.

## Failures

None.

## Environment

- Python 3.12.3 installed. No runtime version is declared in the repo (no `engines`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod`), so no mismatch to report.
- `commands.shellSetup` is empty.
- `discord.py` is not installed, so 21 bot tests skip locally. Install for a full local run: `pip install discord.py` (or `pip install -r bot/requirements.txt` in a venv; the sandbox lacks `python3-venv`).

## Scratch

Removal of `suite-ENG-095-ENG-095` attempted after this report was written; see the handback message for its result.
