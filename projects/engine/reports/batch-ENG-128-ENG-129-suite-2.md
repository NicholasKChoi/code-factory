# batch-ENG-128-ENG-129 suite-2: CI-parity suite gate

Verdict: **PASS**

Branch: `eng-128-question-bot-start-unreachable-and-manual`
Tip SHA: `f374c61721be34689fc63299acb476aff40c4abb` (scratch checkout `suite-ENG-128-ENG-129-a`, verified at this SHA)

## Runs

1. `commands.unit` (`python3 -m unittest discover -s bot/tests`), run through `run.sh`, log at `/tmp/suite-ENG-128-ENG-129-a/suite-ENG-128-ENG-129-a.unit.log`.
   - Summary: `Ran 114 tests in 6.494s`, `OK (skipped=37)`, exit 0.
   - The 37 skips are the known local gap in REPO.md Tooling gaps: `discord.py` is not installed in the sandbox, so the discord bot tests skip. CI installs it and runs them.
2. `commands.acceptanceSetup`: empty, not run.
3. `commands.codegen`: empty, not run.
4. `commands.acceptance` (`python3 -m unittest discover -s tests/acceptance`), run through `run.sh`, log at `/tmp/suite-ENG-128-ENG-129-a/suite-ENG-128-ENG-129-a.acceptance.log`.
   - Summary: `Ran 585 tests in 253.567s`, `OK`, exit 0.
   - The output is full of `ResourceWarning: unclosed file` lines from the test files (`test_checks_evidence.py`, `test_merge_message.py`, `test_pull_main.py`). These are warnings only and do not fail the run.
5. `git status --porcelain` in the scratch after the runs: empty (clean tree).

## Failures

None.

## Environment

- No runtime version is declared in the repo: no `package.json`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod`. The only runtime is Python, installed `3.12.3`, with nothing declared to compare it against.
- `commands.shellSetup` is empty, so `run.sh` loaded nothing extra.
- Local-only gap: `discord.py` is not installed, so 37 bot tests skipped. CI runs them.

## Cleanup

The scratch `suite-ENG-128-ENG-129-a` is removed after this report is written, using `checkout.sh remove`.
