# Suite report: batch ENG-051-ENG-051 (suite-1)

Verdict: **PASS**

Branch: `eng-051-auto-upgrade-state-in-manager-pass`
Tip SHA: `be09722db71780aa0021bca2ff122b7a5f67d0f2`
Base: `main`
Scratch: `suite-ENG-051-ENG-051` (removed, exit 0)

## Runs

| Step | Command | Result |
|------|---------|--------|
| unit | `python3 -m unittest discover -s bot/tests` (commands.unit, full) | `Ran 71 tests in 1.000s`, `OK (skipped=18)` |
| acceptance | `python3 -m unittest discover -s tests/acceptance` (commands.acceptance, full) | `Ran 296 tests in 103.664s`, `OK` |

- acceptanceSetup: empty in REPO.md, not run.
- codegen: empty in REPO.md, not run.
- Logs: `/tmp/suite-ENG-051-ENG-051/suite-ENG-051-ENG-051.unit.log` and `/tmp/suite-ENG-051-ENG-051/suite-ENG-051-ENG-051.acceptance.log` (no `$SCRATCHPAD` set, so `/tmp` was used).
- Tree check: `git status --porcelain` was empty after both runs.

## Skips and notes

- The 18 skipped unit tests are the discord.py bot tests. REPO.md documents this as an environmental gap (discord.py not installed in the sandbox). Not a failure.
- The acceptance run printed many `ResourceWarning: unclosed file` lines from `tests/acceptance/test_checks_evidence.py` (lines 46, 54, 143). They are warnings only and do not fail the run.

## Failures

None.

## Environment

- No runtime version is declared in the repo (no `package.json`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod`, and no `requires-python` in pyproject or setup.cfg). No mismatch to report.
- Installed: Python 3.12.3 (`python3 --version`), run through `scripts/run.sh`.
