# PR #252 rebase onto main

| branch | new tip | own commits | PR base | footer updated |
|---|---|---|---|---|
| eng-155-manage-driver-handoff-and-guide | 17703c52538a430965007a7eda031d4872ecf82b | 4 | main | no (single-PR stack, footer unchanged) |

Replayed `7992c24..origin/eng-155-...` onto origin/main (a15e37b). Force-pushed with lease against 785b80a.

Conflicts, all in the first commit, all mechanical unions of two additive edits:
- commands/init.md, commands/upgrade.md (3 hunks), scripts/allow.sh header: kept main's script list (babysit-start, retro-gather) and added `driver-handoff.py`.
- docs/guide.md: kept main's GATES/BATCH/PR rows (with babysit-start.sh) and re-added the PR's `verdict.py` mentions.
- commands/manage.md (2 hunks): kept main's wording and re-added the PR's Driver handoff routing clause and the passDriver sentence.

Checks: no conflict markers, `bash -n scripts/allow.sh`, and tests/acceptance/test_driver_handoff.py passed (16 tests). No full suite run.
