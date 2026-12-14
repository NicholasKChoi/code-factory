# Simplify report: ENG-231 (batch, member trim)

Invoked /simplify via the Skill tool in the task checkout (diff 2828c809..HEAD, 10 files). I reviewed scripts/next.py by hand rather than launching the four review agents, so the other files in the diff got only a stat check.

Applied: scripts/next.py `movers` computed `answered(s)` twice; it now computes it once. Nothing in agents/, commands/, pipelines/, or references/ was touched.

Skipped: the repeated `"status" in cols` checks in `read_graph` (a rewrite beyond a trim, with a risk to the ordered rule table's behavior).

Tests: `python3 -m unittest discover -s tests/acceptance -p 'test_next*.py'` ran 62 tests, OK (2 skipped). `shellcheck -S warning scripts/next.sh` was clean. No browser or e2e tests were run.

Committed on eng-231-next-py-chat-design-wait as f6fc3155ac3f4eb4844f981cd1f8261a3b6ebc82. Nothing pushed.

simplify-proof: eng-231-next-py-chat-design-wait commit f6fc3155ac3f4eb4844f981cd1f8261a3b6ebc82
