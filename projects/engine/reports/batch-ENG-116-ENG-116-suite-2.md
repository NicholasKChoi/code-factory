# Suite report: batch ENG-116-ENG-116 (suite-2)

Branch: eng-116-bug-tickets-link-docs (standalone, base main)
Tip SHA: 7c0bb709107a2fa9454479538b9cb9a89ae2e614
Scratch checkout: suite-ENG-116-ENG-116 (detached at the tip, removed after this report)

## Verdict

**PASS** for `commands.unit` and for `python3 -m unittest discover -s tests/acceptance`. No failures, no blockers.

Caveat: the unit run skipped 37 of 111 tests because `discord.py` is not installed in this sandbox (REPO.md, Tooling gaps). Those skips are environmental. CI installs `bot/requirements.txt` and runs them.

## Runs

1. `commands.unit`: `python3 -m unittest discover -s bot/tests`, run through run.sh.
   - Summary: `Ran 111 tests in 6.132s` / `OK (skipped=37)`, exit 0.
   - Skips: all 37 are `discord.py not installed`.
   - Log: /tmp/suite-ENG-116-ENG-116/suite-ENG-116-ENG-116.unit.log
2. Acceptance (requested extra, because the branch changes `scripts/ticket-lint.py`): `python3 -m unittest discover -s tests/acceptance`, run through run.sh.
   - Summary: `Ran 528 tests in 186.964s` / `OK`, exit 0.
   - The log has many `ResourceWarning: unclosed file` lines from existing test helpers in `tests/acceptance/test_merge_message.py` and `test_pull_main.py`. They do not fail the run. They are not part of this branch's diff.
   - Log: /tmp/suite-ENG-116-ENG-116/suite-ENG-116-ENG-116.acceptance.log
3. `commands.acceptanceSetup` and `commands.codegen`: both empty in REPO.md, so neither ran.
4. `git status --porcelain` after the runs: empty, clean tree.

## Environment

- Runtime: Python 3.12.3 (run.sh with `commands.shellSetup` empty). The repo declares no `package.json`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod`. CI pins Python 3.12 (`.github/workflows/ci.yml`), which matches. No mismatch.
- Missing optional dependency: `discord.py`. Install command, if a local run is wanted: `python3 -m pip install -r bot/requirements.txt` in a venv. The sandbox lacks `python3-venv`, so this was not attempted.
- `scratchpad` was not set in the environment, so logs went to `/tmp/suite-ENG-116-ENG-116/`. Not under `worktreeRoot` and not in the checkout.

## Failures

None.
