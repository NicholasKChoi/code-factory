# Simplify ENG-001 (batch 1)

New tip: 57840cb6498b852970325e25103357529acea6e6 (was 19fa5e5). Not pushed.

Changes (tests/acceptance/):
- fixture.py: replaced the hand-rolled `_quote` with `shlex.quote`.
- test_fixture.py: removed `test_plugin_root_holds_scripts` (every `run` call already depends on PLUGIN_ROOT, so it adds nothing) and the now-unused `PLUGIN_ROOT` import.

Comments: none violated the comment bar. No style-source or LESSONS rule was undone (LESSONS.md has no entries).

Tests: `python3 -m unittest discover -s tests/acceptance` 27 OK; `python3 -m unittest discover -s bot/tests` 67 OK (18 skipped, discord.py absent). No browser or e2e tests run.
