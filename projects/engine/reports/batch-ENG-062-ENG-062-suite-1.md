# Suite report: batch ENG-062-ENG-062

Verdict: **PASS**

- Top-of-stack SHA: `fce76506acf01ef83fdb80d11fc3e833744a28e6` (branch `eng-062-load-state-version-denied`, standalone, base `main`)
- Scratch checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/suite-ENG-062-ENG-062` (created at the SHA above; HEAD confirmed equal)

## Results

| Step | Command | Result |
|------|---------|--------|
| Unit (commands.unit, full) | `python3 -m unittest discover -s bot/tests` | `Ran 71 tests in 1.009s`, `OK (skipped=18)` |
| Acceptance (commands.acceptance) | `python3 -m unittest discover -s tests/acceptance` | `Ran 306 tests in 102.511s`, `OK` |
| Lint (CI parity, extra) | REPO.md `commands.lint` | exit 0, no output (shellcheck ran) |

- Unit log: `/tmp/suite-ENG-062-ENG-062/suite-ENG-062-ENG-062.unit.log`
- Acceptance log: `/tmp/suite-ENG-062-ENG-062/suite-ENG-062-ENG-062.acceptance.log`
- The 18 skips are the known discord.py gap in REPO.md "Tooling gaps" (bot tests skip without `discord.py`). Environmental, not a failure.
- `acceptanceSetup` and `codegen` are empty in REPO.md; neither was run. No codegen means no codegen dirty-tree check applies.
- Acceptance emitted `ResourceWarning` lines from `tests/acceptance/test_checkout.py:203` and `:214` (unclosed `open()` calls). They do not fail the run; noted for cleanup.

## Tree state

`git status --porcelain` after the runs: empty. The tree is clean.

## Environment

- Python 3.12.3 (via `run.sh`). No `engines`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod` in the checkout, so there is no declared runtime to compare against.
- `commands.shellSetup` is empty.

## Failures

None.

## Cleanup

Scratch remove is run after this report is written: `checkout.sh remove` on `suite-ENG-062-ENG-062`. Logs remain under `/tmp/suite-ENG-062-ENG-062/`.
