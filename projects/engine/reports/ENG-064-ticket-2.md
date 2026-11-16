# ENG-064 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-064-ci-install-discord-py.md

Chore, component bot, Milestone none, Risk low, Priority medium, 0 business-logic LOC, no dependencies.
Adds a CI step in `.github/workflows/ci.yml` that installs `bot/requirements.txt` (pin `discord.py==2.4.0`) before the Unit tests step. Criteria: the discord tests are not skipped in an environment with the requirements installed; enabled tests pass, or failures that point at bot code are reported and not fixed; no assertion weakened; docs and comments that say the tests skip in CI are fixed (`docs/guide.md`, `REPO.md` `commands.unit`); the workflow stays valid. The ticket also asks for a CHANGELOG entry.

Root cause: `bot/tests/test_discord.py` catches `ImportError` and sets `discord = None`, and CI has no discord.py.
Left out of scope: the broad `except ImportError` can also hide a real import bug. Suggest a follow-up backlog item.

Diagrams: none (single-component). Open questions: none. Overlap with open tickets: none checked beyond BACKLOG. Lint passes. No scratch checkout was made.
