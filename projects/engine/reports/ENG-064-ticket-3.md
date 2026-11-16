# ENG-064 ticket report 3 (re-spec 1)

File: tickets/ENG-064-ci-install-discord-py.md. Lint clean.

Folded in the four findings:
1. REPO.md removed from Scope and criteria; `On merge` now has the manager edit of the `commands.unit` comment (Discord tests run in CI, local run without discord.py skips, no test count).
2. docs/guide.md left as is, no doc edit; criterion says guide unchanged.
3. Test-count item dropped.
4. Unverified assumption added (pip install of discord.py==2.4.0 on ubuntu-latest, Python 3.12, imports succeed); criterion added that the PR's CI log shows no test_discord skips. New step named `Install bot dependencies`, before `Unit tests`.

Tagged (respec 1); Re-spec 1 section appended. Diagrams: none required. Open questions: none. No overlap with other tickets.
