# ENG-248 spec-gate report 2

Ticket: `tickets/ENG-248-manage-load-state-script-pointers.md` (Chore, standard, M6). Read at `origin/main` (2489f11).

## Checks

- Lint: no errors. One `review-only` warning (criterion 3). It is prose in a command file, which no test can run, so a reviewer may confirm it. The `sibling-overlap` warnings cover other M6 tickets (ENG-246, 247, 249 to 257) that also name `commands/manage.md`, `docs/guide.md`, `scripts/run-pass.py` and the acceptance tests. They edit other sections or other files, and ENG-258 depends on all of them. They can run in parallel, but expect merge conflicts in `manage.md`.
- Grounded scope: all six headings exist in `commands/manage.md` at origin/main (Load state at line 55, New project 135, Manager lock 145, Files 177, Driver handoff 279, Question board 663). Auto-upgrade and Fallback sit inside Load state. The bold labels other files cite exist: Question board has `**Cap**`, `**Filing**` and `**Closing board check**`. The cross-references from `scripts/run-pass.py`, `docs/guide.md`, `pipelines/milestone.md`, `pipelines/debug.md` and `commands/upgrade.md` all resolve to existing headings.
- Script headers: the `pass-context.sh` header lists the units and the points with no unit, and the exit codes. The `question-bot.sh` header states the start rules and exits 4 and 5. These match the restatements the ticket says to cut.
- Size: the six sections measure about 30 KB at origin/main, which is consistent with the ticket's 29.8 KB. The design M6 byte table gives 46.6 to 33.0 KB across the sections of ENG-248 and ENG-249 together. A cut of at least 7,000 B is feasible.
- Test dependence: only `test_load_budget.py` (`MANAGE_LIMIT = 180000`) and `test_allow_coverage.py` read `manage.md`, as the ticket says. Neither asserts wording.
- Docs: the cut passages stay in the script headers, so no doc becomes untrue. No rule exception is added (item 17 does not apply). Item 16 does not apply because the risk is standard.

## Notes

- origin/main (178,617 B) is ahead of the ticket's stated base c04359b (178,119 B). The design-lane commit changed `manage.md` at lines 113 to 114 and 144 to 147, inside Load state and Manager lock. The size criterion is still measurable by `git show c04359b:commands/manage.md`. The implementer should measure "before" on the branch's actual base and read the new design-lane lines before cutting them.
- The ticket says to keep the "done timing per kind" for Driver handoff in prose, since the docstring does not state it. That is correct. The implementer should confirm against `scripts/driver-handoff.py` as the ticket's rule requires.

## Verdict

verdict: READY
