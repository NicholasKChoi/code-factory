# ENG-258 spec gate (report 2)

Read at origin/main (2489f11). Lint: no errors, one review-only warning on criterion 4.

## Checks

- Grounded scope: `tests/acceptance/test_load_budget.py` has `MANAGE_LIMIT = 180000` and the ratchet comment. `commands/manage.md` has every named section (Plugin script calls, Final summary, Commits, Owner questions, Rules, Mode: `status`). It is 178,617 B at origin/main. The ticket cites 178,119 B at c04359b, which is a stated base.
- Criterion 4 warning: the criterion is a path-level diff check (`git diff --name-only` shows no file under `scripts/`, `agents/`, `pipelines/`, `references/`, `bot/`, or `tests/` beyond the constant). That is mechanical. It also holds in the end state Scope requires, since trims touch only `commands/manage.md`. Judged acceptable.
- Criteria 1 and 2 are test-run outcomes. Criterion 3 is reviewer-confirmed prose rules, allowed for text no test can run.
- Docs: a search for `MANAGE_LIMIT`, 180000, 180,000, and "180 KB" finds the test and `docs/guide.md` lines 645-658. The guide names `MANAGE_LIMIT` but quotes no number, so it stays true.
- Risk standard: `commands/manage.md` is not in `criticalPaths`, and the change alters no behavior.
- Dependencies, size, Decisions, On merge (`none`), Unverified assumptions (`none`), and the open questions field (`none`) are consistent with design/M6.md (M6.1 and M6.5, `MANAGE_LIMIT = 120000` in the last ticket).
- No throwaway overlap. Scope excludes sections other tickets own, except deduplication.
- No exception clause that restates a rule elsewhere. The split condition is a stop rule, not a rule exception.

## Notes

- The "about 3 KB over" split threshold is approximate. The implementer applies it on the measured integrated size, and the report records that size.
- The ticket cannot be implemented until ENG-246 to ENG-257 are integrated. All of them are still draft in TASK-GRAPH, so the manager should schedule it last.

## Verdict
verdict: READY
