# Suite gate: batch ENG-111-ENG-111

**Verdict: PASS** (unit suite, full `commands.unit`)

- Branch: eng-111-board-lock-state-dir
- Top-of-stack SHA: 19e70ccd888fc81438bd9cf1023b9de2207cd3b2 (checked out in scratch, HEAD matches)
- Base: main
- Command: `python3 -m unittest discover -s bot/tests`
- Summary line: `Ran 111 tests in 6.176s` / `OK (skipped=37)`
- Log: /tmp/suite-ENG-111-ENG-111/suite-ENG-111-ENG-111.unit.log (outside the scratch checkout)
- `XDG_STATE_HOME` set to /tmp/suite-ENG-111-ENG-111/xdg, so no lock files went to ~/.local/state.
- acceptanceSetup and codegen: both empty in REPO.md, so neither ran.
- `git status --porcelain` after the run: clean (no output).

## Skips

37 tests skipped. The sampled skip reasons are `discord.py not installed`. `bot/requirements.txt` pins `discord.py==2.4.0`, and it is not installed in this sandbox. CI installs it, so those tests run there. This matches the Tooling gaps note in REPO.md. I did not install it, and I did not confirm that all 37 skips carry that reason, so CI is the check for them.

## Failures

None.

## Environment

- Runtime: Python 3.12.3 (system `python3`).
- Declared runtime: none. The repo has no `package.json`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod`. `commands.shellSetup` is empty, so there was no version to check against.
- `discord.py` is not installed locally (see Skips). Install command for local runs: `pip install -r bot/requirements.txt` in a venv. The sandbox lacks `python3-venv`, so use a venv created elsewhere or rely on CI.

## Scratch

Removed with `checkout.sh remove`, exit 0.
