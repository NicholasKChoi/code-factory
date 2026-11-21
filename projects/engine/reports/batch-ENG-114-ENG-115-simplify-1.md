# Simplify pass: batch ENG-114..ENG-115

Loaded: references/common.md, REPO.md styleSources (CLAUDE.md, references/common.md, commands/upgrade.md), LESSONS.md.

## ENG-114 (eng-114-run-state-dir-empty-xdg)
Ran /simplify on HEAD 9a00048. The diff is one line in bot/run.py plus one test; I reviewed it directly
instead of launching the skill's four review agents. One trim: in bot/tests/test_run_state.py the in-process
check used `mock.patch.dict` plus a conditional `os.environ.pop("XDG_STATE_HOME")`. It now uses
`mock.patch.dict(..., clear=True)`, which gives the same isolation without the branch. Nothing else to
trim: no comments broke the comment bar, and bot/run.py and the CHANGELOG entry were left alone.
Unit tests: `python3 -m unittest discover -s bot/tests` gave 112 tests, OK (37 skipped, discord.py absent).
Trim commit 67fcc19e3eb43a5ef5c669f5b6da2e4b6e207c1c. Nothing pushed.

simplify-proof: eng-114-run-state-dir-empty-xdg commit 67fcc19e3eb43a5ef5c669f5b6da2e4b6e207c1c

## Skipped trims
- ENG-115 (low risk): trim skipped as instructed; /simplify not run.

No rebase: both members are standalone.
