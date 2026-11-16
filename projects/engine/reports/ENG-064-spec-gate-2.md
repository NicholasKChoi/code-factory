# ENG-064 spec gate 2

Verdict: READY

All four gaps from gate 1 are closed.

- REPO.md is out of Scope and the criteria. It is now an `On merge` item for the manager, and the field is a valid single item.
- `docs/guide.md` is left as is, and a criterion pins it unchanged.
- The test-count item is gone. The On merge text says "state no test count".
- The `Unverified assumptions` field now lists the install and import behavior and the silent-ImportError risk. A criterion requires the PR's CI log to show no `test_discord` test skipped.

Checked at origin/main:
- `ci.yml` job `check` has the `Unit tests` step after the Python 3.12 setup, so the new step has a clear place before it.
- `bot/requirements.txt` holds `discord.py==2.4.0`.
- `test_discord.py` catches `ImportError` and has five `skipIf(discord is None)` classes and no other skips, so "no test_discord test skipped" can hold.
- `CHANGELOG.md` has `## Unreleased`.
- No `criticalPaths` entry is touched, so Risk low is right.
- No invariants, contracts, or input validation are involved.
- No other open ticket overlaps.

## Notes

- The Acceptance step runs after install in the same job. Nothing found suggests discord.py affects it, and the criterion that other steps are unchanged covers it.
