# Suite gate: batch ENG-028-ENG-028

## Verdict: PASS

- Branch: eng-028-init-warn-automerge-no-ci
- Tip SHA: 60cc47a2386e98f3167a3b8205141a99aabe6d93
- Scratch checkout: suite-ENG-028-ENG-028 (created at the tip SHA, clean before and after the run)

## Command run

`commands.unit` (exact): `python3 -m unittest discover -s bot/tests`, run through `run.sh`, output teed to `/tmp/suite-ENG-028-ENG-028-unit.log`.

Summary line: `Ran 71 tests in 1.045s` / `OK (skipped=18)`.

The 18 skips are the discord.py tests, which REPO.md documents as skipped without discord.py in a fresh sandbox. They are environmental and expected.

## Not run

- `commands.acceptanceSetup`: empty, nothing to run.
- `commands.codegen`: empty, nothing to run.
- `commands.build` and `commands.lint`: not run, since `commands.unit` is set.

## Working tree

`git status --porcelain` after the run: empty. No codegen dirt.

## Failures

None.

## Environment

- No runtime version file in the checkout (`engines`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, `go.mod` all absent). No mismatch to report.
- Installed: Python 3.12.3 (`python3 --version`). `commands.shellSetup` is empty.
- discord.py not installed: 18 bot tests skipped (known, see REPO.md Tooling gaps).
