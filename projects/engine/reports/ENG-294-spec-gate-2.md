# ENG-294 spec-gate report 2

Read at `origin/main` by file reads only. No scratch checkout was made. The Depends-on tickets ENG-269, ENG-272 and ENG-289 are not integrated; the ticket states which of their end states it assumes.

`ticket-lint.py` reported no errors. It reported sibling-overlap warnings, and one review-only warning on the criterion about docs and the docstring.

## Checks

1. **Grounded scope.** `upgrade-plan.sh`, `plugin.py`, `test_upgrade_plan.py`, `modelcheck.py`, the `models/` dir, `manage.md` lines 108 and 140, and `upgrade.md` line 125 all exist. `scripts/allow.py` line 59 already lists `upgrade-plan`. The ticket's claim that nothing else names the script matches a grep, with one exception below.
2. **Testable criteria.** The criteria are behavioral. The one review-only criterion (docstring, doc names, call forms) is on docs and prompt text, which is allowed. Expected values for the two quirks (a non-object JSON status line and an unreadable listed file) come from running the `.sh`, not from a guess.
3. **Open questions.** None.
4. **Invariants.** Named and consistent.
5. **Contracts.** Names match the M7 design's calling convention.
6. **Size.** About 65 LOC.
7. **Diagrams.** None are needed.
8. **Decisions.** No conflict found.
9. **On merge.** `none` is correct.
10. **Risk.** `standard` holds. No `criticalPaths` entry applies, because `lock.sh` is only called and not changed here. It is called as `lock.py status`, which ENG-289 ports.
11. **Docs.** `manage.md` lines 108 and 140 and `upgrade.md` line 125 are in Scope. No other doc names the script.
12. **Input validation.** The input is not a trust-boundary structure of more than 5 fields, so this does not apply.
13. **Correct as written.** The ticket's account of the base `.sh` matches the code: the exit mapping, the guard rule, `head -5`, the callee order, and the messages. A non-object JSON line crashes the heredoc interpreter, so the script exits 1. The ticket pins that by recording it.
14. **No throwaway work.** No overlap found.
15. **Unverified assumptions.** Listed.
16. **Hotspots.** Not applicable at `standard` risk.
17. **Rule exceptions.** None added.

## Notes (non-blocking)

- `tests/acceptance/test_python_allow_rules_migration.py:374` runs `scripts/upgrade-plan.sh`. The ticket's "search `tests/`" rule covers it. That test's scratch must also hold `plugin.py` and the three callee `.py` files.
- ENG-270, ENG-271 and ENG-273 edit `commands/manage.md` and `commands/upgrade.md` too, and none depends on another. The edits touch different lines and merge cleanly. Whoever merges second rebases.
- ENG-269, ENG-272 and ENG-289 are `needs_spec` or `draft`. The ticket is ready as a spec, but cannot be built until they land.

## Verdict
verdict: READY
