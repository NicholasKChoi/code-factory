# ENG-064: Install discord.py in CI so the Discord bot tests run

- **Type**: Chore
- **Component**: bot
- **Milestone**: none
- **Priority**: medium
- **Risk**: low
- **Invariants**: none
- **Unverified assumptions**: `pip install -r bot/requirements.txt` (`discord.py==2.4.0`) succeeds on `ubuntu-latest` with Python 3.12, and the installed library makes the `test_discord.py` imports succeed. `test_discord.py` swallows `ImportError`, so a bad install would go green with the tests skipped; only the PR's CI log shows it.
- **LOC estimate**: 0 (one CI workflow step plus a changelog entry; no business logic)
- **Depends on**: none
- **On merge**: update the `commands.unit` comment in `REPO.md` (state branch, manager edit after merge): the Discord tests now run in CI, and a local run without discord.py still skips them; state no test count
- **Source**: BACKLOG.md standalone chore (ENG-059 tech-lead report; suite report shows `OK (skipped=21)`)

## Context

`.github/workflows/ci.yml` runs `python3 -m unittest discover -s bot/tests` on a plain `setup-python`
interpreter with no `discord.py`. `bot/tests/test_discord.py` catches the `ImportError` from
`import discord` / `import run` / `import discord_transport` and sets `discord = None`, so every
`skipIf(discord is None, ...)` class skips: the Discord transport, router, and boot-drive tests never
run in CI. The pinned dependency already lives in `bot/requirements.txt`. No behavior the owner sees
changes.

## Scope

- `.github/workflows/ci.yml`, job `check`: add a step named `Install bot dependencies` before the
  `Unit tests` step that installs `bot/requirements.txt` into the job's Python, so the pin has one source.
- Run the now-enabled tests. If some fail, fix a test only when the fix is trivial (a stale fixture
  or an import path); a failure that points at bot code, or needs a design call, is not fixed here:
  report it with the test name and failure, and ask for it to be split out as a ticket.
- `docs/guide.md` (the unit-test line, "Discord tests run when discord.py is installed") is already
  correct: leave it as is, no doc edit. `REPO.md` lives on the state branch, so it is not changed in
  this ticket (see On merge).
- `CHANGELOG.md`: an entry under `## Unreleased`.

**Out of scope:** changing the `skipIf` guards or the `try/except ImportError` in
`bot/tests/test_discord.py` (including making an unexpected import error fail loudly); the bot's venv
install in `scripts/question-bot.sh`; changing the pinned discord.py version; the acceptance step.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] The CI job has an `Install bot dependencies` step, before `Unit tests`, installing `bot/requirements.txt`; (respec 1) the
      implementer shows a `-v` run of `python3 -m unittest discover -s bot/tests` in an environment
      with that file installed (a venv is fine) where no `test_discord` test is skipped, and records
      the result.
- [ ] Every test the enabled run executes passes, or each failing one is listed in the report with its
      failure and is left unfixed because the cause is in bot code.
- [ ] No test assertion is weakened or deleted to make the enabled run pass; any trivial test fix is
      listed in the report.
- [ ] Pre-existing tests keep their assertions.
- [ ] `docs/guide.md` is unchanged and no file outside the code repo is edited. (respec 1)
- [ ] The PR's CI log for the `Unit tests` step shows the run with no `test_discord` test skipped,
      confirming the install worked on `ubuntu-latest`. (respec 1)
- [ ] `.github/workflows/ci.yml` stays valid YAML and its other steps are unchanged.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-16

- Underspecified: Scope edited `REPO.md` (state branch, outside the PR), called an already-correct guide line stale, carried a vague test-count item, and listed no unverified assumption.
- Changed: REPO.md edit moved to On merge; guide left as is; test-count item dropped; install step named; assumption and CI-log criterion added.
- Stands: the CI step approach and all test-run criteria.
