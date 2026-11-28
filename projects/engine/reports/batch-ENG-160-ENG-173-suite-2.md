# Suite report: batch-ENG-160-ENG-173 (standalone, one run per branch)

Commands: `commands.unit` = `python3 -m unittest discover -s bot/tests` (full command, verdict source).
`commands.acceptanceSetup` and `commands.codegen` are empty, so neither ran. `commands.build` and `commands.lint` were not needed.

## Per task

### ENG-160 - PASS
- Branch: eng-160-run-pass-parallel-cap-test-deterministic @ 64e6712e6967264fab781d6429daabe66479899e
- Unit: `Ran 113 tests in 6.532s`, `OK (skipped=36)`
- Extra (not in the gate): `commands.acceptance` on this tip, `Ran 865 tests in 519.033s`, `OK`. The branch only touches `tests/acceptance/test_run_pass.py`, which `commands.unit` never runs, so this is the only run that exercises its change.
- Scratch tree clean after run.

### ENG-167 - PASS
- Branch: eng-167-rebased-pr-restarts-babysitting @ d5d9078dbecb1a56f77c7f930ebc6fe7404a5a5f
- Unit: `Ran 113 tests in 6.564s`, `OK (skipped=36)`
- Extra: `commands.acceptance`, `Ran 873 tests in 504.373s`, `OK`. Covers the new `tests/acceptance/test_babysit_start.py` (212 lines), which `commands.unit` never runs.
- Scratch tree clean after run.

### ENG-173 - PASS
- Branch: eng-173-document-acceptance-teardown-rule @ 818db06b9b8ac09d4759d7e898d8a919c6e0ff75
- Unit: `Ran 113 tests in 6.638s`, `OK (skipped=36)`
- Only `CLAUDE.md` changed (+8 lines), so no acceptance run was needed.
- Scratch tree clean after run.

## Failures
None.

## Environment
- Runtime: no `package.json`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod` in any checkout, and `commands.shellSetup` is empty. Python 3.12.3 ran the suites. No mismatch.
- Skips: 36 tests per run are skipped with `discord.py not installed` (`bot/tests/test_board.py`, `test_intake.py`, `test_run_state.py`, `test_discord.py`, `test_sync.py`). `bot/requirements.txt` pins `discord.py==2.4.0`, which is not installed locally. CI installs it, so those tests are not exercised by this run. This is environmental, and none of the three diffs touch `bot/`.

## Logs
- `/tmp/scratch-suite/suite-ENG-160-ENG-173-1/unit.log`, `acceptance.log`
- `/tmp/scratch-suite/suite-ENG-160-ENG-173-2/unit.log`, `acceptance.log`
- `/tmp/scratch-suite/suite-ENG-160-ENG-173-3/unit.log`

## Verdict

verdict: PASS
sha: d5d9078dbecb1a56f77c7f930ebc6fe7404a5a5f
environment: ok
