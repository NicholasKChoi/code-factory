# Suite report: batch ENG-177-ENG-177

Scope: ENG-177 alone (standalone, base main). Task branch `eng-177-cut-ci-time`, tip `2b7e41a5b81568218704cb7623dde69dafd1004e`.
Scratch checkout `suite-ENG-177-ENG-177` created at the tip with the branch listed; tree clean before and after the run.

## Run

- `commands.shellSetup`: empty. `commands.acceptanceSetup`: empty (not run). `commands.codegen`: empty (not run).
- `commands.unit` (`python3 -m unittest discover -s bot/tests`), run through `run.sh`, log at `/tmp/suite-ENG-177-ENG-177/unit.log`:
  `Ran 113 tests in 6.583s` / `OK (skipped=36)`, exit 0.
- Skipped 36: the discord bot tests skip because `discord.py` is not installed in this sandbox (REPO.md "Tooling gaps"; CI installs it). Environmental, not a failure. These 36 were not exercised by this run.
- `git status --porcelain` after the run: empty. No codegen dirtiness.

## Not covered by this gate

- `commands.acceptance` (`python3 -m unittest discover -s tests/acceptance`) is not the verdict command for this gate, so it was not run. It holds the ticket's new `tests/acceptance/test_ci_shard.py`, which therefore has no suite result here. The manager should run it or the PR's CI run must cover it.

## Environment

- No runtime version file in the checkout (`package.json`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, `go.mod` all absent), so there is no declared version to compare against. Python 3 ran the suite. Nothing declared, nothing mismatched.

## Failures

None.

## Verdict

verdict: PASS
sha: 2b7e41a5b81568218704cb7623dde69dafd1004e
environment: ok
