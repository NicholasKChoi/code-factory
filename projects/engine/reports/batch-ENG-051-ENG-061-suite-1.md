# Suite report: batch ENG-051-ENG-061 (suite-1)

Three standalone branches, each based on `origin/main`, run one at a time in the scratch checkout
`suite-ENG-051-ENG-061` (removed after each branch, exit 0 each time).

## Verdicts

| Branch | Tip SHA | Unit | Acceptance | Lint | Verdict |
|--------|---------|------|------------|------|---------|
| eng-051-auto-upgrade-state-in-manager-pass | 7056786db67f6cf7f8bd5fdb9d71dd31d1a72afb | `Ran 71 tests`, `OK (skipped=18)` | `Ran 306 tests`, `OK` | exit 0 | PASS |
| eng-060-batch-gate-recheck-simplify-rewrite | a5c97f5bfe871d6b7df59d5b18734e737086d904 | `Ran 71 tests`, `OK (skipped=18)` | `Ran 294 tests`, `OK` | exit 0 | PASS |
| eng-061-checks-evidence-qualified-at-test | 7286848b3f9b8f4072ae1f6145c7fba85083595a | `Ran 71 tests`, `OK (skipped=18)` | `Ran 294 tests`, `OK` | exit 0 | PASS |

Commands (REPO.md `commands`, run through `scripts/run.sh`):
- unit: `python3 -m unittest discover -s bot/tests` (verdict command, full suite)
- acceptance: `python3 -m unittest discover -s tests/acceptance` (CI runs it; run as parity check)
- lint: the `commands.lint` string (bash -n, py_compile, `shellcheck -S warning` over `scripts/*.sh` and `migrations/*.sh`)

Git status in each scratch after all three commands: empty for every branch (no dirty tree).

acceptanceSetup and codegen are empty in REPO.md; not run.

## Skips and notes

- The 18 skipped unit tests per branch are the discord.py bot tests. REPO.md documents discord.py as
  absent in a fresh sandbox (environmental, not a failure).

## Failures

None on any of the three branches.

## Environment

- No runtime version is declared in the repo (no `package.json`, `.nvmrc`, `.node-version`,
  `.python-version`, `.tool-versions`, `go.mod`, and no `requires-python`). No mismatch to report.
- `commands.shellSetup` is empty. Installed: Python 3.12.3, shellcheck present at `/usr/bin/shellcheck`.
- discord.py not installed (see skips above). To run the skipped tests: `pip install discord.py`
  in a venv (`bot/requirements.txt`); the sandbox lacks `python3-venv`.

## Logs

Outside the scratch and outside `worktreeRoot`, in `/tmp/suite-ENG-051-ENG-061/` (no scratchpad set):
- `suite-ENG-051-ENG-061.eng-051.{unit,acceptance,lint}.log`
- `suite-ENG-051-ENG-061.eng-060.{unit,acceptance,lint}.log`
- `suite-ENG-051-ENG-061.eng-061.{unit,acceptance,lint}.log`
