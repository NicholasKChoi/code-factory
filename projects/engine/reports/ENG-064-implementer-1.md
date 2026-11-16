# ENG-064 implementer report 1

- Branch eng-064-ci-install-discord-py, tip 39f89ab86c9f6a0c8667dfe2e8e4072800efce98, base origin/main (232acad).
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-064-ci-install-discord-py

## Files
- .github/workflows/ci.yml: new step `Install bot dependencies` (`python3 -m pip install -r bot/requirements.txt`) before `Unit tests`; other steps unchanged.
- CHANGELOG.md: entry under Unreleased.

## Tests
- Enabled run in a uv venv with bot/requirements.txt installed (`/tmp/eng064venv/bin/python -m unittest discover -s bot/tests -v`): Ran 74, OK, no skips (the 21 test_discord tests all report ok). Without discord.py (system python): 74 tests, OK (skipped=21).
- No test failures, no test edited, no assertion changed. No new tests (CI-only change); no mutation checks applicable.
- Not run: lint/build/acceptance (no script or code changed; build and codegen unset). ci.yml parsed as YAML without error.
- docs/guide.md unchanged; no file outside the code repo edited.

## Doc claims
- CHANGELOG: "CI installs `bot/requirements.txt` before the unit tests, so the Discord transport, router, and boot-drive tests run there instead of skipping for lack of `discord.py`." True per ci.yml step order; CI behavior itself is unverified until the PR's CI log.

## Unverified
- `pip install` on ubuntu-latest / Python 3.12 works: not reproduced here (sandbox has no pip; used `uv pip install` with the same file). The PR's `Unit tests` log must show no skips.

## Notes
- Out-of-scope: none.
- On merge (manager): update the `commands.unit` comment in REPO.md (currently says "71 tests"; Tooling gaps also says 18 bot tests skip, actual is 21).

Status: needs_review
