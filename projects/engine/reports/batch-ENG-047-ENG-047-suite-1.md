# Suite report: batch ENG-047-ENG-047 (suite-1)

Verdict: **PASS**

- Branch: `eng-047-checkout-is-ancestor-fail-closed` (listed as the top branch; base `main`)
- Top-of-stack SHA: `4f419ec15c1a335c29edf37442181869023926ab`
- Scratch checkout: `suite-ENG-047-ENG-047` (created at the SHA, removed after the run; remove succeeded)

## Commands run

- `commands.acceptanceSetup`: empty, not run.
- `commands.codegen`: empty, not run.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`), run through `run.sh`, log at `/tmp/suite-ENG-047-ENG-047/suite-ENG-047-ENG-047.unit.log` (`$SCRATCHPAD` and `$TMPDIR` were unset, so `/tmp` was used).
  - Summary: `Ran 71 tests in 1.044s` / `OK (skipped=18)`
  - The 18 skips are the known discord.py tests (REPO.md "Tooling gaps"; `discord.py` not installed). Environmental, not a failure.
- `git status --porcelain` after the run: clean (empty output).

## Failures

None.

## Environment

- No runtime version is declared in the repo (no `engines`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod`). Nothing to check against.
- Installed: Python 3.12.3. `commands.shellSetup` is empty.
- Not a mismatch, but noted: `bot/tests` discord.py tests skip (18 of 71) because `discord.py` is absent in this sandbox.
