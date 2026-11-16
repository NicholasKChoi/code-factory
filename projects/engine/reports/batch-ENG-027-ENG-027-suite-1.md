# Suite report: batch ENG-027-ENG-027 (suite-1)

Verdict: **PASS**

- Branch: eng-027-close-source-issue-on-merge
- Tip SHA: 8415a7133f16aa8228a0b47992281f9259d95883
- Scratch checkout: `$FACTORY_DIR/worktrees/suite-ENG-027-ENG-027` (created at the tip SHA, clean before and after the run)
- Command run: `commands.unit` = `python3 -m unittest discover -s bot/tests`, run through `run.sh`
- Log: `$PROJECT_DIR/reports/batch-ENG-027-ENG-027-suite-1.unit.log`
- Summary line: `Ran 71 tests in 1.012s` / `OK (skipped=18)`

## Failures

None.

## Skips

18 tests skipped. The skips are the discord.py tests in `bot/tests`, which need `discord.py` (bot/requirements.txt). The known gap is in REPO.md "Tooling gaps", so this is environmental and not a failure.

## Environment

- No runtime version is declared: `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, and `go.mod` are absent in the repo root, and `commands.shellSetup` is empty. Installed: Python 3.12.3. Nothing to compare against.
- `commands.acceptanceSetup` is empty and was not needed (unit suite only).
- `commands.codegen` is empty; skipped.
- `commands.lint` and `commands.acceptance` were not run; the verdict is from `commands.unit`, as instructed.

## Tree state

`git status --porcelain` in the scratch checkout after the run: empty. Clean.

## Scratch removal

`checkout.sh remove` was attempted with the wrong first argument (the repo root instead of `$PROJECT_DIR`), and it exited 2 with "no REPO.md". Nothing was removed. The scratch checkout `suite-ENG-027-ENG-027` still exists under `$FACTORY_DIR/worktrees/`. It is deferred cleanup: remove it with `checkout.sh remove "$PROJECT_DIR" suite-ENG-027-ENG-027`.
