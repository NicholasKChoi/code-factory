# Suite report: batch ENG-317-ENG-317

Ticket ENG-317. Top-of-stack SHA 5afb52fa02abe345125d6f2b3d47f4c3269308a5 on branch eng-317-upgrade-plan-fail-closed (base origin/main).

Scratch checkout: `$FACTORY_DIR/worktrees/suite-ENG-317-ENG-317` at 5afb52fa02abe345125d6f2b3d47f4c3269308a5 (`checkout.py scratch`, branch listed so the SHA resolves).

## Environment

- Python installed: 3.12.3. The repo declares no runtime version (no `engines`, `.nvmrc`, `.node-version`, `.python-version`, or `.tool-versions`; no `go.mod`). Nothing to mismatch.
- `commands.shellSetup` is empty; no setup run.
- `commands.codegen` is empty; not run.
- `commands.acceptanceSetup` is empty; not run.
- `commands.unit` is set, so `build` and `lint` were not run.
- Git status after the run: clean (no output from `git status --porcelain`).

## Unit

Command, run through `run-command.py` in the scratch:

`python3 -m unittest discover -s bot/tests`

Output teed to `/tmp/suite-scratch/suite-ENG-317-ENG-317/unit.log`. A verbose re-run (`discover -v`) went to `/tmp/suite-scratch/suite-ENG-317-ENG-317/unit-v.log`, which gave the skip reasons below.

Summary line: `Ran 163 tests in 7.095s` / `OK (skipped=66)`.

### Skipped tests (66)

All 66 skips have the cause `discord.py not installed`. This is the `@unittest.skipIf(discord is None, ...)` guard in `bot/tests/test_discord.py`. REPO.md `## Tooling gaps` names `discord.py` as absent in a fresh sandbox, and CI installs it, so the skip is permitted. The verdict stays PASS.

The 66 are the tests in the `bot/tests/test_discord.py` classes guarded at lines 122, 146, 323, 357, 438, 513, 659, and 733. The individual names are in the verbose log.

No other skip occurred. The root-only skip at `bot/tests/test_board.py:423` did not fire, because the run uid is 1000.

## Failures

None.

## Verdict

verdict: PASS
sha: 5afb52fa02abe345125d6f2b3d47f4c3269308a5
environment: ok
