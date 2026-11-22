# ENG-136 acceptance-test 7

Verdict: no tests written. No commit. Tip checked: 1428e6ba2d192ef2cd1fde6b22779a6907193601.

The diff against origin/main touches `bot/run.py`, `bot/tests/test_discord.py`, `docs/guide.md`, `pipelines/discovery.md`, and `CHANGELOG.md`.

The configured harness (`tests/acceptance/test_<script>.py`) runs scripts and migrations as subprocesses on a scratch repo. Nothing in this diff is a script or migration. The one runtime change is removing the bot's discovery task from `start_up`. That is inside a Discord bot process, and the bot's unit tests (`commands.unit`) own it. The rest is docs and a changelog line, and common.md bars tests that assert doc wording.

Criteria not expressible in this harness:
- Criterion 1 (`start_up` appends only the request loop, with the other steps in order): bot unit-test territory, covered by the implementer's `test_discord.py`.
- Criterion 2 (removed names deleted): no boundary to drive.
- Criteria 4 and 5 (docs agree): doc wording, which is not tested.
- Criterion 6 (changelog entry): same.

Mutation checks: none. No test was added, so no `mutate-<id>` scratch was created.

Harness runs: none (nothing to run).
