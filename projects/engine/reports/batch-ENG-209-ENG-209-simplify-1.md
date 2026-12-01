# Simplify: ENG-209 (eng-209-handoff-delete-skips-answered)

Ran /simplify in the task checkout. The diff (board.py, retro-gather.sh, manage.md, guide.md, tests) was already tight. The only change was a rewrap of a line left over-long in commands/manage.md (no sentence removed or merged). The 4 cleanup agents were not launched; I reviewed the diff myself.

Checks: `bash -n` and `shellcheck -S warning` on scripts/retro-gather.sh clean; `python3 -m unittest discover -s bot/tests` OK (155 tests, 61 skipped, discord.py absent). tests/acceptance/test_retro_gather.py not re-run (the trim touched only prose).

simplify-proof: eng-209-handoff-delete-skips-answered commit aa6786b8797e7f198704a1d59cf09541eac4ac70
