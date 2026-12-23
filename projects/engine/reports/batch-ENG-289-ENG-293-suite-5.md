# Suite report: batch ENG-289 + ENG-293 (suite-5)

## Result

Command run in each scratch checkout: `python3 -m unittest discover -s bot/tests` (`commands.unit`, verbatim from REPO.md). `commands.acceptanceSetup` and `commands.codegen` are empty, so no setup or codegen step ran. `commands.unit` is set, so `build` and `lint` were not run.

| Run | Scratch | Tip | Summary line | Tree after run |
|---|---|---|---|---|
| Batch ENG-289-ENG-293 (top of stack, branch eng-293-port-discovery) | suite-289-293 | e2ec5dd5472ccec7fb7c398b423e0c3df3499a83 | `Ran 163 tests`, `OK (skipped=66)` | clean (`git status --porcelain` empty) |
| ENG-289 alone (branch eng-289-port-lock) | suite-289-289 | 5b8845354e9bb14d805540e57978e75a67c7b8f9 | `Ran 163 tests`, `OK (skipped=66)` | clean |

Logs: `/tmp/cf-suite/suite-289-293/unit.log`, `/tmp/cf-suite/suite-289-293/unit-verbose.log`, `/tmp/cf-suite/suite-289-289/unit.log`.

No test failed in either run. Both runs give the same 163 tests and the same 66 skips.

## Skipped tests

All 66 skips are in `bot/tests/test_discord.py`. Each one reports `skipped 'discord.py not installed'`. The skip is a stated, permitted cause: REPO.md `## Tooling gaps` names `discord.py` (bot/requirements.txt) as not installed in a fresh sandbox and says the discord bot tests skip locally and run in CI, which installs it. `python3 -c "import discord"` fails here with `ModuleNotFoundError`. The verdict stays PASS under common.md Tests.

Caveat: these 66 Discord tests did not execute in this suite run. CI runs them and remains the check for them.

## Environment

- Python 3.12.3 is the runtime through `scripts/run.sh`. The repo declares no runtime version (no `package.json`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod`), so there is no mismatch.
- `discord.py` is not installed in this sandbox. This is the Tooling gaps item above, not a mismatch.
- `hypothesis` is not installed here either. It only affects the acceptance suite, which this batch did not run.

## Verdict

verdict: PASS
sha: e2ec5dd5472ccec7fb7c398b423e0c3df3499a83
environment: ok
