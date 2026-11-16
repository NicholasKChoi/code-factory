# Simplify ENG-059

Result: trim committed. Prior tip 6077767.

- Code (bot/run.py, tests): no change; already minimal, nothing to reuse or cut.
- Rewrapped three over-long prose lines in commands/manage.md and docs/guide.md to the surrounding width.
- Unit tests: `python3 -m unittest discover -s bot/tests` OK, 74 run, 21 skipped (discord.py absent).
- Nothing pushed.
