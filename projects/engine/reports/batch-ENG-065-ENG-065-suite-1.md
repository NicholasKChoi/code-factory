# Suite gate: ENG-065 (allow-coverage acceptance test)

Verdict: **PASS** (unit suite). Branch `eng-065-allow-coverage-acceptance-test`, tip `05a389b4f35e08c32e24b5012fcbd9e51dafa6e9`, base `main`.

## Run

- Scratch checkout: `suite-ENG-065-ENG-065` at 05a389b (top of stack, single task), created by `checkout.sh scratch`.
- `commands.acceptanceSetup`: empty, not needed.
- `commands.codegen`: empty, skipped.
- `commands.unit` run exactly as `python3 -m unittest discover -s bot/tests` through `run.sh`, output at `/tmp/suite-ENG-065-ENG-065/suite-ENG-065-ENG-065.unit.log` (scratchpad env unset, so `/tmp` fallback).
  - Summary: `Ran 74 tests in 1.033s`, `OK (skipped=21)`, exit 0.
  - Skips: 21 discord bot tests, because `discord.py` is not installed in this sandbox. This is the known environmental gap in REPO.md "Tooling gaps"; CI installs it.
- `git status --porcelain` after the run: clean (empty).

## Not run by this gate

- `commands.acceptance` (`python3 -m unittest discover -s tests/acceptance`) was not run. That is the command that runs the new `tests/acceptance/test_allow_coverage.py` in CI. Common.md reserves `commands.acceptance` runs for acceptance-test, so the owner or acceptance-test should cover it. Lint was not run either, because `commands.unit` is non-empty.

## Environment

- Runtime: `python3` 3.12.3 installed. No `engines`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod` in the repo, so there is no declared version to compare against. No mismatch.
- `discord.py` missing (see Run above).

## Failures

None.

## Blockers

None.
