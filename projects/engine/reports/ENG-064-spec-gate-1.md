# ENG-064 spec gate 1

Verdict: NEEDS_SPEC

## Gaps

1. Scope / Acceptance (REPO.md) - Scope and criterion 5 name the `commands.unit` comment in `REPO.md` "(state dir)". `REPO.md` lives on the state branch (`code-factory-state`), not in the code repo, so the task branch and PR cannot change it and review cannot verify it in the diff. An implementer would either edit a file outside the checkout or skip it. Fix: drop REPO.md from Scope and the criteria. Have the manager edit the `commands.unit` comment after merge, and list it under `On merge` (currently `none`) as "update `commands.unit` comment in REPO.md: discord tests now run in CI". Alternatively, state that the implementer reports the exact replacement wording and the manager applies it.

2. Acceptance criterion 5 - Wrong premise for docs/guide.md. `docs/guide.md:354` already reads `# Discord tests run when discord.py is installed`. It does not say the tests skip in CI, so the criterion "no doc says the Discord tests are skipped in CI" already holds for the guide. The only stale text is REPO.md's `71 tests, ~1s; discord.py tests skip without it` (gap 1). Fix: either state that the guide line is correct as is, or require a wording change that adds a fact, e.g. "CI installs `bot/requirements.txt`, so the Discord tests run there". Do not leave Scope telling the implementer to fix a line that is already true.

3. Scope, REPO.md test-count comment ("may also be stale") - vague, and a hand-counted number goes stale. Fix: the comment states no test count, or it is updated by running the suite. Prefer removing the number.

4. Unverified assumptions: `none` - The change rests on a real-environment behavior that no test can fake: `pip install -r bot/requirements.txt` (discord.py==2.4.0) succeeds on `ubuntu-latest` with Python 3.12, and the installed library makes the `test_discord` imports succeed. The silent `except ImportError` in `test_discord.py` (explicitly out of scope) means a bad install would go green with the tests skipped again. Fix: list that assumption. Add a criterion that the CI log of the PR's `Unit tests` step shows the run with 0 skipped from `test_discord`. The reviewer or babysitter can confirm this on the PR.

## Checks passed

- Grounded: `.github/workflows/ci.yml` job `check` has `Unit tests` as the step to follow; `bot/requirements.txt` holds `discord.py==2.4.0`; `test_discord.py` has five `skipIf(discord is None)` classes.
- Open questions none; Risk low is fine (no criticalPaths touched; `bot/sync.py` is not changed); no invariants touched; no contracts; no input validation; Milestone `none` needs no design decision.
- Bot imports are stdlib plus discord (aiohttp comes with discord.py), so requirements.txt alone is enough.
- No throwaway overlap checked beyond this ticket's own scope (no TASK-GRAPH conflict found in the ticket text).

## Notes

- Criterion 1 reads "The CI `Unit tests` step runs with discord.py installed"; this is checkable in the diff (new install step before `Unit tests`). Name the step in Scope so the check is unambiguous.
- `CHANGELOG.md` has an `## Unreleased` section, so that Scope item is fine.
