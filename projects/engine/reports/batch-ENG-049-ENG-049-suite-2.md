# Suite report: batch ENG-049-ENG-049

- Verdict: PASS
- Top-of-stack SHA: aad37f4b6bfd40028ba41dc5f13134295d4fbcc3 (branch eng-049-retro-pick-reconciles-open-prs)
- Scratch checkout: suite-ENG-049-ENG-049 (created by checkout.sh scratch at the SHA above)

## Command run

- `commands.unit` (`python3 -m unittest discover -s bot/tests`), run through `scripts/run.sh` with a
  `timeout 500` prefix, output teed to `/tmp/suite-ENG-049-ENG-049/suite-ENG-049-ENG-049.unit.log`
  (outside the scratch checkout and outside `worktreeRoot`).
- `commands.acceptanceSetup` and `commands.codegen` are empty in REPO.md; neither was run.
- `commands.unit` is set, so `build` and `lint` were not run.

## Summary line

`Ran 71 tests in 1.001s` / `OK (skipped=18)`, exit 0.

The 18 skips are the discord.py tests, which skip when discord.py is not installed. REPO.md
("Tooling gaps") lists this as a known sandbox gap, so it is environmental and not a failure.

## Tree state

`git status --porcelain` in the scratch checkout after the run: empty (clean).

## Environment

- No runtime version is declared in the repo: no `package.json`, `.nvmrc`, `.node-version`,
  `.python-version`, `.tool-versions`, or `go.mod`. No mismatch to report.
- Installed: Python 3.12.3.
- discord.py is not installed in this sandbox, so 18 bot tests skip (known gap in REPO.md).

## Failures

None.
