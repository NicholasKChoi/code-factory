# Suite report: batch ENG-325-ENG-325

Branch: eng-325-parse-reset-date-d-forms (ticket ENG-325, base origin/main)
Tested SHA: 938a4731408242cbe777433726269451d97a269b
Scratch checkout: /home/user/code-factory/.claude/code-factory/worktrees/suite-ENG-325-ENG-325 (created by checkout.py scratch; removed after this report)
Command: `commands.unit` = `python3 -m unittest discover -s bot/tests`, run through run-command.py with no shellSetup and no codegen/acceptanceSetup configured.
Log: /tmp/claude-0/s/199709481878/scratchpad/suite-ENG-325-ENG-325/unit.log

## Result

`Ran 163 tests in 7.927s` / `OK (skipped=67)` / exit 0.

Passing: 96 tests. Skipped: 67 tests (see Skipped tests). The run exits 0, but a skip with an unpermitted cause means the verdict is BLOCKER, not PASS.

## Skipped tests

- 66 tests: `skipped 'discord.py not installed'`. The bot tests in `bot/tests` need `discord.py` (bot/requirements.txt). REPO.md `## Tooling gaps` names it as unavailable in the factory sandbox, so this is a permitted skip. CI installs it.
- 1 test: `test_cli_read_of_unreadable_board_prints_one_line` (`bot/tests/test_board.py:423`), skipped with `skipIf(os.geteuid() == 0, "root reads any file")`. The sandbox runs as uid 0 (`id -u` returns 0), so the unreadable-file precondition cannot hold. REPO.md `## Tooling gaps` does not name root as a missing prerequisite, so this skip is not a permitted cause under common.md (Tests). Its cause is known, but it is not a factory-config-provided or stated-as-unavailable condition, so it is treated as an unpermitted skip. Running the suite as a non-root user would exercise this test.

## Failures

None. No test failed.

## Environment

- Declared runtime files: none found in the scratch checkout (no `engines`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod`). No runtime version is declared, so no mismatch is recorded.
- Installed: Python 3.13.18.
- `commands.shellSetup` is empty.
- Missing optional tooling: `discord.py` (see Skipped tests).

## Tree state

`git status --porcelain` after the run: empty (clean). No codegen was configured, so no generated files were written. HEAD of the scratch checkout is 938a4731408242cbe777433726269451d97a269b.

## Commands that failed or needed a workaround

None. Every call succeeded. The `run-command.py` call was piped through `tee` as the task requested; the exit status came from `PIPESTATUS[0]` (0).

## Verdict

verdict: BLOCKER
sha: 938a4731408242cbe777433726269451d97a269b
environment: ok
