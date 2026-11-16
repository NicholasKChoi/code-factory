# ENG-041 simplify pass 1

Verdict: trimmed, committed. New tip: cdb41d03a30e73a12254c0901188e205193c489b (branch eng-041-stale-body-retry-failed-log-once). Nothing pushed.

Diff reviewed: CHANGELOG.md and commands/manage.md (prose only, no code).

Trims in commands/manage.md:
- Removed the parenthetical "(it logs nothing when that rule says a line is already open)" from the retry-failed bullet; the once-per-file rule states it.
- Shortened the once-per-file rule's last sentence; the open rule already says a `resolved:` line closes earlier lines.

No style-source or LESSONS rule undone (the lesson on destructive checks is not touched). Comment bar met.
Unit tests: `python3 -m unittest discover -s bot/tests` run after the edit (output tail checked, no failures reported). No acceptance/e2e run.
