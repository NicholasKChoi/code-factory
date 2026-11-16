# Suite report: batch ENG-049-ENG-049 (suite-1)

Verdict: PASS

Branch: eng-049-retro-pick-reconciles-open-prs
Tip SHA: a006e40e699d08d88997c6bf76551573e030d514
Scratch checkout: suite-ENG-049-ENG-049 (removal attempted after this report)

## Commands

- commands.unit: `python3 -m unittest discover -s bot/tests`
  - Log: /tmp/suite-ENG-049-ENG-049/suite-ENG-049-ENG-049.unit.log
  - Summary: `Ran 71 tests in 1.011s` / `OK (skipped=18)`
  - Skips are the 18 discord.py bot tests (discord.py not installed; known from REPO.md Tooling gaps).
  - Verdict comes from the full command, not a subset.
- commands.acceptance: `python3 -m unittest discover -s tests/acceptance`
  - Log: /tmp/suite-ENG-049-ENG-049/suite-ENG-049-ENG-049.acceptance.log
  - Summary: `Ran 272 tests in 89.995s` / `OK`
  - The log contains many ResourceWarning lines (unclosed files in tests/acceptance/test_checkout.py, e.g. lines 219, 1642, 1763). They are warnings only; the run passed. Not a failure.
- commands.acceptanceSetup: empty, nothing run.
- commands.codegen: empty, nothing run.
- commands.build and commands.lint were not run; commands.unit is set.

## Working tree

`git status --porcelain` after both suites: empty. No dirty tree.

## Environment

- No declared runtime version file in the checkout (no `engines`/package.json, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, `go.mod`). No mismatch to report.
- Installed: Python 3.12.3 (python3).
- Logs were written under /tmp, outside worktreeRoot and the scratch checkout.

## Failures

None.

## Classification

Not applicable (no failures).
