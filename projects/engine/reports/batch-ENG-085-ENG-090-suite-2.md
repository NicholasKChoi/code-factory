# Suite report: batch ENG-085 and ENG-090 (standalone branches, run separately)

Both branches base on main f7824b1. Each was checked out in scratch checkout `suite-ENG-085-ENG-090` (reused, removed at the end). Commands from REPO.md: `commands.unit`, `commands.lint`, `commands.acceptance`. `commands.acceptanceSetup` and `commands.codegen` are empty, so neither ran.

## Verdicts

| Branch | Tip SHA | unit | lint | acceptance | Verdict |
|---|---|---|---|---|---|
| eng-085-checkout-bound-fetch-https-fallback | 3769edc42f44ae7322bfce612b02dd1d3bdb3613 | OK, 83 ran, 21 skipped | exit 0, no warnings | OK, 388 ran | PASS |
| eng-090-designer-trace-caller-arguments | d862002af7cc9a5eb7c017b327d306844135c686 | OK, 83 ran, 21 skipped | exit 0, no warnings | OK, 379 ran | PASS |

No failures on either branch. No classifications to report.

After each run, `git status --porcelain` in the scratch checkout was empty. The only entries were ignored `__pycache__` directories, which the tree check does not count. Nothing was committed.

## Per-branch detail

### eng-085-checkout-bound-fetch-https-fallback (3769edc)
- Commands:
  - `python3 -m unittest discover -s bot/tests`
  - the REPO.md lint command
  - `python3 -m unittest discover -s tests/acceptance`
- unit: `Ran 83 tests in 2.519s`, `OK (skipped=21)`.
- lint: exit 0, no output. shellcheck ran, since the "not found; skipped" message did not print.
- acceptance: `Ran 388 tests in 136.227s`, `OK`.
- Logs: `/tmp/suite-ENG-085-ENG-090/suite-ENG-085-ENG-090.unit.log`, `/tmp/suite-ENG-085-ENG-090/suite-ENG-085-ENG-090.acceptance.log`.

### eng-090-designer-trace-caller-arguments (d862002)
- Commands: same three.
- unit: `Ran 83 tests in 2.508s`, `OK (skipped=21)`.
- lint: exit 0, no output.
- acceptance: `Ran 379 tests in 116.435s`, `OK`.
- Logs: `/tmp/suite-ENG-085-ENG-090/suite-ENG-090.unit.log`, `/tmp/suite-ENG-085-ENG-090/suite-ENG-090.acceptance.log`.

## Environment

- Runtime version check: the repo declares no runtime version. There is no `engines` field, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod`. Installed Python is 3.12.3. Nothing to compare, so no mismatch.
- `commands.shellSetup` is empty. Every command ran through `scripts/run.sh`.
- The 21 skipped unit tests are the discord bot tests. `discord.py` is not installed in this sandbox, which REPO.md "Tooling gaps" documents. CI installs it, so these tests run there and are not verified here.
- The acceptance runs printed many `ResourceWarning: unclosed file` lines from `tests/acceptance/test_checkout.py` and `test_pull_main.py`. These are warnings only; all tests passed. They are not a failure, but they are test hygiene the owner may want to fix.

## Scratch

The scratch checkout was reset to each branch in turn through `checkout.sh scratch`, which clears the previous scratch first. It is removed at the end of this run.
