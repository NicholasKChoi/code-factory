# Simplify ENG-072

Verdict: nothing worth trimming; no change, no commit.

Reviewed the diff against fc8d420 (next.sh, both acceptance tests, manage.md, common.md, CHANGELOG).
The old `last()` helper was replaced by shared `numbered`/`latest`/`awaits_gate`, which the pick and the
new subcommands all reuse, so there is no duplication left. The usage and validation block is
minimal, and the comments are at the bar (they state contracts, not narration).

Checks, all on the unchanged tip 35d1a7f:
- bash -n and shellcheck -S warning on scripts/next.sh: clean.
- python3 -m unittest discover -s tests/acceptance: 337 tests OK.
- python3 -m unittest discover -s bot/tests: 74 tests OK (21 skipped).
