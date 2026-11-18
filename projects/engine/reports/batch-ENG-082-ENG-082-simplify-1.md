# Simplify ENG-082

Verdict: trim committed. New tip 91ccc75606a429e3c179956fd9220b920dea4395 (was 75c99dc). Nothing pushed.

- scripts/graph.sh: the history_state awk state `"ticked"` (a Rework section whose boxes are all ticked) renamed `"rework"`. The name had described the opposite of the open case and now states the section kind.
- commands/manage.md: re-spec sentence shortened and wrapped to the surrounding line width.
- No change to behaviour, CHANGELOG, tests, or comments (comment bar already met).

Checks: bash -n and shellcheck -S warning clean on graph.sh; tests/acceptance/test_graph.py 13 tests OK. No browser or end-to-end tests run.
